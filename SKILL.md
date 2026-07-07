---
name: huggingface-daily-papers
description: >-
  Fetches Hugging Face Daily Papers, produces daily digest reports, and
  searches or deep-dives papers by domain or keywords with detailed analysis.
  Use when the user asks for daily papers, paper digest, research roundup,
  arXiv trends, HF papers summary, or wants in-depth interpretation of papers
  in a specific field (e.g. LLM, VLA, diffusion, RAG, robotics).
---

# Hugging Face Daily Papers

Two workflows: **daily digest** and **domain deep dive**. Always fetch real data before writing; never invent paper titles or findings.

## Quick routing

| User intent | Workflow |
|-------------|----------|
| "今天的 daily paper" / "daily digest" / "论文日报" | [Daily digest](#daily-digest-workflow) |
| "关注 X 领域" / "搜索 Y 关键词" / "详细解读这篇" | [Domain deep dive](#domain-deep-dive-workflow) |
| User shares HF or arXiv URL/ID | Parse ID → metadata + markdown → deep dive on that paper |
| "下载论文" / "download papers" | [Download papers](#download-papers-workflow) |

Parse paper IDs from: `huggingface.co/papers/{id}`, `arxiv.org/abs/{id}`, bare `{id}` like `2606.29526`.

---

## Data fetching

**Preferred:** run the bundled script (stdlib only):

```bash
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py daily --date YYYY-MM-DD --sort publishedAt --limit 50
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py search "your keywords" --limit 30
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py metadata PAPER_ID
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py markdown PAPER_ID
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py download PAPER_ID -o hf-papers/downloads/papers --format both
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py download-daily --date YYYY-MM-DD -o hf-papers/downloads/daily --format pdf
```

**Fallback:** `curl` the same endpoints (see [reference.md](reference.md)).

**PDF note:** Hugging Face does **not** host PDFs. PDF downloads use arXiv: `https://arxiv.org/pdf/{id}.pdf`. HF only provides metadata JSON and optional markdown (`.md`).

- Default date: today (user local date if known, else UTC).
- **Daily digest MUST use `--sort publishedAt`** (not `trending`). See [Date and sort pitfalls](#date-and-sort-pitfalls).
- Paginate with `--limit` up to 100; increase `max_pages` in script if needed.
- On network failure: retry once, then report the error clearly.

For deep analysis, fetch **metadata first**, then **markdown** for top papers. If markdown 404s, use abstract + arXiv fallback.

### Date and sort pitfalls

| `sort` | With `date=2026-07-07` | Use for daily digest? |
|--------|------------------------|------------------------|
| **`publishedAt`** | Papers **submitted to Daily Papers on that date** | **Yes (default)** |
| `trending` | **Global all-time hot papers** (SkillOpt 251↑, LlamaFactory 2024…) | **No** |

The script defaults to `publishedAt` and filters by `submittedOnDailyAt` matching the date. Never use `sort=trending` for a daily digest unless the user explicitly asks for "全站热门" / "all-time trending".

Always pass **`--date YYYY-MM-DD`** explicitly. Verify fetched papers: arXiv IDs like `2607.xxxxx` and `submitted_on_daily_at` should match the target date.

---

## Daily digest workflow

Copy and track:

```
Progress:
- [ ] Resolve target report path for the date
- [ ] Check whether report already exists (skip if yes)
- [ ] Fetch daily papers (trending, limit 30–50)
- [ ] Cluster by theme
- [ ] Highlight top papers (upvotes + relevance)
- [ ] Write digest report
- [ ] Save report to resolved path (see below)
```

### Skip if today's report already exists (default)

Before fetching papers or writing anything, **resolve the target file path** (see [Save report](#save-report-required-by-default)) and check whether it already exists.

**If the file exists and is non-empty:**

- **Do not** re-fetch daily papers, regenerate, or overwrite the file.
- Read the existing report and show the user a brief reply: confirm the path, optionally paste executive summary / top highlights from the file.
- Offer to open the file or run a deep dive on specific papers if useful.

**Only regenerate when the user explicitly asks**, e.g.:

- 「重新生成」「更新报告」「refresh」「regenerate」「overwrite」
- Or a **different date** than the existing file
- Or a **different output path** than the existing file

Config: `.cursor/hf-papers-watch.json` → `"skip_existing_report": true` (default). Set `false` to always regenerate.

### Save report (required by default)

After writing the digest, **always save** the full report as a markdown file unless the user explicitly says not to.

**Resolve save path** in this priority order:

1. **User-specified path** in the prompt (absolute or relative to workspace), e.g. `保存到 docs/papers/2026-07-06.md`
2. **Project config** `.cursor/hf-papers-watch.json` → `report_path` (see [Report path config](#report-path-config))
3. **Default:** `{workspace}/hf-papers/reports/daily/{YYYY-MM-DD}.md`

Rules:

- Create parent directories if missing (`mkdir -p` equivalent).
- Filename: `{YYYY-MM-DD}.md` for daily digest; `{YYYY-MM-DD}-{slug}.md` for domain deep dives.
- After saving, tell the user the **absolute path** and confirm success.
- Chat output can be a shorter summary; the file should contain the **full** report.

### Steps

1. **Fetch** the target date's daily papers with **`--sort publishedAt --date YYYY-MM-DD`** (strict date filter on).
2. **Cluster** papers into 4–8 themes (e.g. LLM reasoning, VLA/robotics, diffusion, RAG, safety, training efficiency). A paper may appear in one primary theme.
3. **Rank** within each theme by upvotes; note submitter/org when notable.
4. **Summarize** each highlighted paper in 2–4 sentences: problem → method → result → why it matters.
5. **Synthesize** cross-cutting trends for **Trend signals** and pick top 3–5 for **Worth a deeper read**.
6. **Save** using the required five-section template below.

### User interest filter (optional)

If the user names domains or keywords (e.g. "我只关心 VLA 和 diffusion"):

- Filter and boost matching papers in **概览** (mark with ★ or list matched IDs first).
- Expand matched papers with more detail in **解读**; keep others brief.
- Do not add extra top-level sections; stay within the five-section template.

### Daily digest report template (required)

**Always save** to `{report_path}/{YYYY-MM-DD}.md` (default: `hf-papers/reports/daily/2026-07-07.md`).

Use **exactly** these five sections, in this order. Do not rename, omit, or reorder them. Write in the user's language for prose; keep section headings as shown below.

```markdown
# Daily Papers Digest — {YYYY-MM-DD}

> Source: [Hugging Face Daily Papers](https://huggingface.co/papers) · {N} papers reviewed

## Executive summary

{3–5 sentences: dominant themes, standout papers, what's heating up today}

## 概览

{Table of all reviewed papers, sorted by upvotes descending}

| 论文 | 主题 | ↑ | 一句话 |
|------|------|---|--------|
| [{title}](https://huggingface.co/papers/{id}) | {theme} | {n} | {one-line takeaway} |

{If user specified keywords: add a short note above the table listing matched papers, or duplicate matched rows at the top with ★}

## 解读

{Grouped by theme; 4–8 themes. For each highlighted paper (top papers + notable ones):}

### {Theme name}

**[{Title}](https://huggingface.co/papers/{id})** · `{id}` · ↑{upvotes}

- **问题：** {problem}
- **方法：** {approach}
- **结果：** {results / evidence}
- **为何关注：** {why it matters}

{Repeat per paper within theme. Brief one-liner OK for lower-upvote papers.}

## Trend signals

- {Cross-paper pattern 1}
- {Cross-paper pattern 2}
- {3–5 bullets total}

## Worth a deeper read

1. **[{Title}](https://huggingface.co/papers/{id})** — {reason}
2. **[{Title}](https://huggingface.co/papers/{id})** — {reason}
3. **...** — {top 3–5 picks}
```

**Formatting rules:**

- File path: `hf-papers/reports/daily/{YYYY-MM-DD}.md` unless user or config overrides `report_path`.
- Every paper cited must link to `https://huggingface.co/papers/{id}`.
- **概览** = compact table only; no long prose.
- **解读** = detailed problem → method → results → why care.
- Chat reply can be shorter; the **saved file must follow the full template**.

### Project folder layout (required)

All outputs live under `{root_path}/` (default: `hf-papers/`):

```
hf-papers/
├── reports/
│   └── daily/
│       └── {YYYY-MM-DD}.md              # Daily digest（日报）
├── downloads/
│   ├── daily/
│   │   └── {YYYY-MM-DD}/                # Batch from daily feed
│   │       ├── {id}.pdf
│   │       └── {id}.md
│   └── papers/
│       └── {id}.pdf                     # Single ad-hoc download
└── deep-dives/
    ├── {YYYY-MM-DD}-{topic-slug}.md     # Domain / keyword deep dive
    └── {id}-{short-title}.md            # Single paper interpretation
```

Create parent directories if missing.

### Report path config

If `{workspace}/.cursor/hf-papers-watch.json` exists, read it before saving:

```json
{
  "root_path": "hf-papers",
  "report_path": "hf-papers/reports/daily",
  "download_path": "hf-papers/downloads/daily",
  "paper_download_path": "hf-papers/downloads/papers",
  "deep_dive_path": "hf-papers/deep-dives",
  "save_reports": true,
  "skip_existing_report": true,
  "language": "zh"
}
```

| Field | Default | Description |
|-------|---------|-------------|
| `root_path` | `hf-papers` | Root folder for all HF papers outputs |
| `report_path` | `hf-papers/reports/daily` | Daily digest reports |
| `download_path` | `hf-papers/downloads/daily` | Batch daily downloads (`{date}/` subfolder added) |
| `paper_download_path` | `hf-papers/downloads/papers` | Single-paper PDF/markdown downloads |
| `deep_dive_path` | `hf-papers/deep-dives` | Domain deep dives and single-paper interpretations |
| `save_reports` | `true` | Set `false` to skip auto-save |
| `skip_existing_report` | `true` | If daily report for that date exists, do not regenerate |
| `language` | match user | Report language hint |

---

## Download papers workflow

When the user asks to download papers (single, batch from daily digest, or top-N from a report):

```
Progress:
- [ ] Resolve paper IDs (from daily fetch, search, or user list)
- [ ] Resolve output directory
- [ ] Download PDF and/or markdown
- [ ] Report saved file paths
```

### Sources

| Asset | Source | Endpoint |
|-------|--------|----------|
| Metadata | Hugging Face | `GET /api/papers/{id}` |
| Markdown | Hugging Face | `GET /papers/{id}.md` (arXiv HTML based; may 404) |
| **PDF** | **arXiv (not HF)** | `https://arxiv.org/pdf/{id}.pdf` |

There is **no** Hugging Face PDF download API. Always use arXiv for PDFs.

### Resolve output directory

1. User-specified path in prompt
2. `.cursor/hf-papers-watch.json` → `download_path` (daily batch) or `paper_download_path` (single)
3. Default daily batch: `{workspace}/hf-papers/downloads/daily/{YYYY-MM-DD}/`
4. Default single: `{workspace}/hf-papers/downloads/papers/`

### Commands

```bash
# Single paper: PDF + markdown
python scripts/fetch_papers.py download 2607.02642 -o hf-papers/downloads/papers --format both

# PDF only
python scripts/fetch_papers.py download 2607.02642 -o papers --format pdf

# All papers from today's daily feed
python scripts/fetch_papers.py download-daily --date 2026-07-07 -o hf-papers/downloads/daily --format pdf --limit 20

# Filenames with title slug
python scripts/fetch_papers.py download 2607.02642 -o papers --use-title
```

### After daily digest

If the user wants report + downloads together:

1. Generate and save the digest report (existing workflow).
2. Download PDFs for all papers in the digest, or only top-N / matched keywords.
3. Tell the user both the report path and download directory with file counts.

On partial failure (markdown 404, network error), continue other papers and summarize successes/failures.

---

## Domain deep dive workflow

For "关注 X 领域", recurring keyword watches, or "详细解读" on specific papers.

```
Progress:
- [ ] Clarify scope (keywords, time range, depth)
- [ ] Search + optional daily/week fetch
- [ ] Shortlist candidates
- [ ] Fetch full content for top picks
- [ ] Write detailed interpretations
- [ ] Save report to resolved path (see [Project folder layout](#project-folder-layout-required))
```

### Save deep dive reports

After writing a domain deep dive or single-paper interpretation, **save to `deep_dive_path`**:

| Type | Filename | Example |
|------|----------|---------|
| Domain / keywords | `{YYYY-MM-DD}-{topic-slug}.md` | `2026-07-07-world-models.md` |
| Single paper | `{id}-{short-title-slug}.md` | `2607.02642-gigaworld.md` |

Resolve path: prompt指定 > `deep_dive_path` in config > default `hf-papers/deep-dives/`.

Do **not** save deep dives into `report_path` (daily reports only).

### Steps

1. **Scope**
   - Keywords / domain (required unless a specific paper ID/URL is given).
   - Time: default last 7 days via `daily --week` or combine `search` + recent daily fetch.
   - Depth: `overview` (5–10 papers, paragraph each) or `deep` (2–5 papers, full breakdown).

2. **Discover**
   - `search "keywords"` for semantic recall across indexed papers.
   - Supplement with `daily --week {ISO-WEEK}` or `--month` to catch trending submissions search may miss.
   - Deduplicate by paper ID.

3. **Shortlist** (deep mode: top 2–5)
   - Relevance to query
   - Upvotes / community signal
   - Has code, models, or project page (bonus for actionable research)

4. **Enrich** each shortlisted paper:
   - `metadata PAPER_ID` → authors, links, ai_summary
   - `markdown PAPER_ID` → methods, experiments
   - Linked models/datasets/spaces via API filters (see reference.md)

5. **Interpret** — go beyond abstract restatement:
   - Core contribution vs prior work
   - Method intuition (architecture, training, data)
   - Evidence quality (benchmarks, ablations, limitations stated by authors)
   - Practical impact (deployable? compute cost? open weights?)
   - Open questions and follow-ups

### Deep dive report template

```markdown
# Research Deep Dive — {DOMAIN / KEYWORDS}

> Scope: {keywords} · {time range} · {N} papers surveyed, {M} analyzed in depth

## Overview
{Paragraph: what's active in this space right now}

## Key papers

### 1. [{Title}]({url}) (`{id}`)
**Authors:** ... · **Upvotes:** ... · **Links:** [Code](...) · [Project](...) · [Model](...)

#### TL;DR
{2–3 sentences}

#### Problem & motivation
...

#### Method
{Explain as if teaching a colleague; use diagrams in prose if helpful}

#### Experiments & results
| Benchmark | Result | vs baseline |
|-----------|--------|-------------|

#### Strengths
- ...

#### Limitations & risks
- ...

#### Relation to your interests
{Tie back to user's stated domain/goals}

---

### 2. ...

## Comparative lens
| Paper | Core idea | Best for | Gap |
|-------|-----------|----------|-----|

## Recommended reading order
1. ...

## Suggested follow-ups
- Papers to watch next week
- Related search queries for the next run
```

### Recurring watch (optional)

If the user wants ongoing tracking, offer to save a watch config in the workspace at `.cursor/hf-papers-watch.json`:

```json
{
  "keywords": ["VLA", "vision language action", "embodied AI"],
  "themes": ["robotics", "world models"],
  "depth": "overview",
  "root_path": "hf-papers",
  "report_path": "hf-papers/reports/daily",
  "download_path": "hf-papers/downloads/daily",
  "paper_download_path": "hf-papers/downloads/papers",
  "deep_dive_path": "hf-papers/deep-dives",
  "download_format": "both"
}
```

On subsequent runs, read this file and merge with any new user instructions.

---

## Quality rules

- **Ground every claim** in fetched metadata or markdown; label inference as inference.
- **Cite links** for every paper: `https://huggingface.co/papers/{id}`.
- **Chinese or English:** match the user's language.
- **Don't skip negative space:** mention when evidence is thin or benchmarks are narrow.
- **Compute budget:** daily digest ≈ metadata only; deep dive ≈ markdown for ≤5 papers unless user asks for more.

## Additional resources

- API details: [reference.md](reference.md)
- Single-paper lookup/read: use `huggingface-papers` skill if available
