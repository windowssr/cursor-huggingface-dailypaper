#!/usr/bin/env python3
"""Fetch Hugging Face Daily Papers and search results as JSON."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any


BASE_URL = "https://huggingface.co/api"
HF_PAPERS_URL = "https://huggingface.co/papers"
ARXIV_PDF_URL = "https://arxiv.org/pdf/{paper_id}.pdf"
USER_AGENT = "cursor-huggingface-daily-papers-skill/1.1"


def _request(url: str, *, timeout: int = 120) -> urllib.request.Request:
    return urllib.request.Request(url, headers={"User-Agent": USER_AGENT})


def _get(url: str) -> Any:
    try:
        with urllib.request.urlopen(_request(url), timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise SystemExit(f"HTTP {exc.code} for {url}: {body[:500]}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Network error for {url}: {exc.reason}") from exc


def _download_bytes(url: str, dest: Path, *, timeout: int = 120) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(_request(url, timeout=timeout), timeout=timeout) as resp:
            data = resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise RuntimeError(f"HTTP {exc.code} for {url}: {body[:300]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error for {url}: {exc.reason}") from exc
    dest.write_bytes(data)


def _safe_stem(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^\w\- ]+", "", text, flags=re.UNICODE).strip()
    cleaned = re.sub(r"\s+", "-", cleaned)
    cleaned = cleaned[:80].strip("-")
    return cleaned or fallback


def _paper_id(entry: dict[str, Any]) -> str | None:
    paper = entry.get("paper") or entry
    return paper.get("id") or paper.get("arxivId")


def _normalize_daily_entry(entry: dict[str, Any]) -> dict[str, Any]:
    paper = entry.get("paper") or entry
    return {
        "id": _paper_id(entry),
        "title": paper.get("title"),
        "authors": paper.get("authors"),
        "summary": paper.get("summary") or paper.get("ai_summary"),
        "ai_summary": paper.get("ai_summary"),
        "upvotes": entry.get("paperUpvotes") or paper.get("upvotes") or 0,
        "submitter": entry.get("submitter") or paper.get("submitter"),
        "published_at": paper.get("publishedAt"),
        "submitted_on_daily_at": paper.get("submittedOnDailyAt"),
        "url": f"https://huggingface.co/papers/{_paper_id(entry)}" if _paper_id(entry) else None,
        "github_repo": paper.get("githubRepo"),
        "project_page": paper.get("projectPage"),
    }


def _submitted_on_daily_date(entry: dict[str, Any]) -> str | None:
    paper = entry.get("paper") or entry
    submitted = paper.get("submittedOnDailyAt") or entry.get("submittedOnDailyAt")
    if not submitted:
        return None
    return submitted[:10]


def fetch_daily_papers(
    *,
    target_date: str | None = None,
    week: str | None = None,
    month: str | None = None,
    sort: str = "publishedAt",
    limit: int = 50,
    max_pages: int = 5,
    strict_date: bool = True,
) -> list[dict[str, Any]]:
    """Fetch daily papers.

    IMPORTANT: sort=trending returns globally trending papers (often old/high-upvote),
    NOT papers submitted on the requested date. For a specific day's feed, use
    sort=publishedAt (default) and strict_date=True.
    """
    results: list[dict[str, Any]] = []
    for page in range(max_pages):
        params: dict[str, str | int] = {"p": page, "limit": min(limit, 100), "sort": sort}
        if target_date:
            params["date"] = target_date
        if week:
            params["week"] = week
        if month:
            params["month"] = month
        url = f"{BASE_URL}/daily_papers?{urllib.parse.urlencode(params)}"
        batch = _get(url)
        if not batch:
            break
        for entry in batch:
            if target_date and strict_date and _submitted_on_daily_date(entry) != target_date:
                continue
            results.append(_normalize_daily_entry(entry))
            if len(results) >= limit:
                break
        if len(batch) < params["limit"] or len(results) >= limit:
            break
    return results[:limit]


def search_papers(query: str, limit: int = 30) -> list[dict[str, Any]]:
    params = {"q": query, "limit": min(limit, 120)}
    url = f"{BASE_URL}/papers/search?{urllib.parse.urlencode(params)}"
    batch = _get(url)
    out: list[dict[str, Any]] = []
    for entry in batch:
        paper = entry.get("paper") or entry
        pid = paper.get("id") or paper.get("arxivId")
        out.append(
            {
                "id": pid,
                "title": paper.get("title"),
                "authors": paper.get("authors"),
                "summary": paper.get("summary") or paper.get("ai_summary"),
                "ai_summary": paper.get("ai_summary"),
                "url": f"https://huggingface.co/papers/{pid}" if pid else None,
                "score": entry.get("score"),
            }
        )
    return out


def fetch_paper_metadata(paper_id: str) -> dict[str, Any]:
    return _get(f"{BASE_URL}/papers/{paper_id}")


def fetch_paper_markdown(paper_id: str) -> str:
    try:
        with urllib.request.urlopen(_request(f"{HF_PAPERS_URL}/{paper_id}.md"), timeout=60) as resp:
            return resp.read().decode(errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return ""
        raise SystemExit(f"HTTP {exc.code} fetching markdown for {paper_id}") from exc


def download_paper(
    paper_id: str,
    output_dir: Path,
    *,
    formats: set[str],
    use_title: bool = False,
) -> dict[str, Any]:
    """Download paper assets. PDF comes from arXiv; markdown from Hugging Face."""
    output_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {
        "paper_id": paper_id,
        "saved": [],
        "skipped": [],
        "errors": [],
    }

    title = paper_id
    if use_title:
        try:
            meta = fetch_paper_metadata(paper_id)
            title = meta.get("title") or paper_id
        except SystemExit:
            title = paper_id

    stem = f"{paper_id}-{_safe_stem(title, paper_id)}" if use_title else paper_id

    if "pdf" in formats:
        pdf_path = output_dir / f"{stem}.pdf"
        try:
            _download_bytes(ARXIV_PDF_URL.format(paper_id=paper_id), pdf_path)
            result["saved"].append(str(pdf_path.resolve()))
        except RuntimeError as exc:
            result["errors"].append({"format": "pdf", "message": str(exc)})

    if "markdown" in formats or "md" in formats:
        md_path = output_dir / f"{stem}.md"
        try:
            markdown = fetch_paper_markdown(paper_id)
            if markdown:
                md_path.write_text(markdown, encoding="utf-8")
                result["saved"].append(str(md_path.resolve()))
            else:
                result["skipped"].append({"format": "markdown", "reason": "not_available_on_hf"})
        except SystemExit as exc:
            result["errors"].append({"format": "markdown", "message": str(exc)})

    return result


def download_daily_papers(
    *,
    output_dir: Path,
    formats: set[str],
    target_date: str | None = None,
    week: str | None = None,
    month: str | None = None,
    sort: str = "publishedAt",
    limit: int = 50,
    use_title: bool = False,
    strict_date: bool = True,
) -> dict[str, Any]:
    papers = fetch_daily_papers(
        target_date=target_date,
        week=week,
        month=month,
        sort=sort,
        limit=limit,
        strict_date=strict_date,
    )
    downloads: list[dict[str, Any]] = []
    for entry in papers:
        pid = entry.get("id")
        if not pid:
            continue
        downloads.append(download_paper(pid, output_dir, formats=formats, use_title=use_title))

    return {
        "output_dir": str(output_dir.resolve()),
        "count": len(downloads),
        "downloads": downloads,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Hugging Face papers")
    sub = parser.add_subparsers(dest="command", required=True)

    daily = sub.add_parser("daily", help="Fetch daily papers feed")
    daily.add_argument("--date", help="YYYY-MM-DD (default: today)")
    daily.add_argument("--week", help="ISO week, e.g. 2026-W27")
    daily.add_argument("--month", help="Month, e.g. 2026-07")
    daily.add_argument("--sort", default="publishedAt", choices=["publishedAt", "trending"],
                       help="publishedAt = papers submitted on that date (default); trending = global all-time hot list")
    daily.add_argument("--limit", type=int, default=50)
    daily.add_argument("--no-strict-date", action="store_true",
                       help="Do not filter by submittedOnDailyAt (not recommended for daily digest)")

    search = sub.add_parser("search", help="Search papers by keyword")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=30)

    meta = sub.add_parser("metadata", help="Fetch paper JSON metadata")
    meta.add_argument("paper_id")

    md = sub.add_parser("markdown", help="Fetch paper markdown content")
    md.add_argument("paper_id")

    dl = sub.add_parser("download", help="Download paper PDF (arXiv) and/or markdown (HF)")
    dl.add_argument("paper_id")
    dl.add_argument("--output-dir", "-o", default="hf-papers/downloads/papers", help="Output directory")
    dl.add_argument(
        "--format",
        "-f",
        action="append",
        choices=["pdf", "markdown", "md", "both"],
        default=["both"],
        help="Download format (default: both)",
    )
    dl.add_argument("--use-title", action="store_true", help="Include sanitized title in filename")

    dl_daily = sub.add_parser("download-daily", help="Download papers from daily feed")
    dl_daily.add_argument("--date", help="YYYY-MM-DD (default: today)")
    dl_daily.add_argument("--week", help="ISO week, e.g. 2026-W27")
    dl_daily.add_argument("--month", help="Month, e.g. 2026-07")
    dl_daily.add_argument("--sort", default="publishedAt", choices=["publishedAt", "trending"])
    dl_daily.add_argument("--limit", type=int, default=50)
    dl_daily.add_argument("--output-dir", "-o", default="hf-papers/downloads/daily", help="Output directory")
    dl_daily.add_argument(
        "--format",
        "-f",
        action="append",
        choices=["pdf", "markdown", "md", "both"],
        default=["both"],
        help="Download format (default: both)",
    )
    dl_daily.add_argument("--use-title", action="store_true", help="Include sanitized title in filename")

    args = parser.parse_args()

    def _normalize_formats(values: list[str]) -> set[str]:
        out: set[str] = set()
        for value in values:
            if value == "both":
                out.update({"pdf", "markdown"})
            else:
                out.add("markdown" if value == "md" else value)
        return out or {"pdf", "markdown"}

    if args.command == "daily":
        target = args.date or date.today().isoformat()
        data = fetch_daily_papers(
            target_date=target if not args.week and not args.month else None,
            week=args.week,
            month=args.month,
            sort=args.sort,
            limit=args.limit,
            strict_date=not args.no_strict_date,
        )
        print(json.dumps({"date": target, "count": len(data), "papers": data}, ensure_ascii=False, indent=2))
    elif args.command == "search":
        data = search_papers(args.query, limit=args.limit)
        print(json.dumps({"query": args.query, "count": len(data), "papers": data}, ensure_ascii=False, indent=2))
    elif args.command == "metadata":
        print(json.dumps(fetch_paper_metadata(args.paper_id), ensure_ascii=False, indent=2))
    elif args.command == "markdown":
        content = fetch_paper_markdown(args.paper_id)
        if not content:
            print(json.dumps({"error": "markdown_not_available", "paper_id": args.paper_id}), file=sys.stderr)
            sys.exit(1)
        print(content)
    elif args.command == "download":
        result = download_paper(
            args.paper_id,
            Path(args.output_dir),
            formats=_normalize_formats(args.format),
            use_title=args.use_title,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result["saved"]:
            sys.exit(1)
    elif args.command == "download-daily":
        target = args.date or date.today().isoformat()
        out_dir = Path(args.output_dir)
        if args.date and not args.week and not args.month:
            out_dir = out_dir / target
        result = download_daily_papers(
            output_dir=out_dir,
            formats=_normalize_formats(args.format),
            target_date=target if not args.week and not args.month else None,
            week=args.week,
            month=args.month,
            sort=args.sort,
            limit=args.limit,
            use_title=args.use_title,
            strict_date=True,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        saved_count = sum(len(item["saved"]) for item in result["downloads"])
        if saved_count == 0:
            sys.exit(1)


if __name__ == "__main__":
    main()
