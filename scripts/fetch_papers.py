#!/usr/bin/env python3
"""Fetch Hugging Face Daily Papers and search results as JSON."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime
from typing import Any


BASE_URL = "https://huggingface.co/api"


def _get(url: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "cursor-huggingface-daily-papers-skill/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise SystemExit(f"HTTP {exc.code} for {url}: {body[:500]}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Network error for {url}: {exc.reason}") from exc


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


def fetch_daily_papers(
    *,
    target_date: str | None = None,
    week: str | None = None,
    month: str | None = None,
    sort: str = "trending",
    limit: int = 50,
    max_pages: int = 5,
) -> list[dict[str, Any]]:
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
        results.extend(_normalize_daily_entry(e) for e in batch)
        if len(batch) < params["limit"]:
            break
        if len(results) >= limit:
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
    req = urllib.request.Request(
        f"https://huggingface.co/papers/{paper_id}.md",
        headers={"User-Agent": "cursor-huggingface-daily-papers-skill/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode(errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return ""
        raise SystemExit(f"HTTP {exc.code} fetching markdown for {paper_id}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Hugging Face papers")
    sub = parser.add_subparsers(dest="command", required=True)

    daily = sub.add_parser("daily", help="Fetch daily papers feed")
    daily.add_argument("--date", help="YYYY-MM-DD (default: today)")
    daily.add_argument("--week", help="ISO week, e.g. 2026-W27")
    daily.add_argument("--month", help="Month, e.g. 2026-07")
    daily.add_argument("--sort", default="trending", choices=["trending", "publishedAt"])
    daily.add_argument("--limit", type=int, default=50)

    search = sub.add_parser("search", help="Search papers by keyword")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=30)

    meta = sub.add_parser("metadata", help="Fetch paper JSON metadata")
    meta.add_argument("paper_id")

    md = sub.add_parser("markdown", help="Fetch paper markdown content")
    md.add_argument("paper_id")

    args = parser.parse_args()

    if args.command == "daily":
        target = args.date or date.today().isoformat()
        data = fetch_daily_papers(
            target_date=target if not args.week and not args.month else None,
            week=args.week,
            month=args.month,
            sort=args.sort,
            limit=args.limit,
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


if __name__ == "__main__":
    main()
