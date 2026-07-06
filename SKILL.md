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

Parse paper IDs from: `huggingface.co/papers/{id}`, `arxiv.org/abs/{id}`, bare `{id}` like `2606.29526`.

---

## Data fetching

**Preferred:** run the bundled script (stdlib only):

```bash
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py daily --date YYYY-MM-DD --sort trending --limit 50
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py search "your keywords" --limit 30
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py metadata PAPER_ID
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py markdown PAPER_ID
```

**Fallback:** `curl` the same endpoints (see [reference.md](reference.md)).

- Default date: today (user local date if known, else UTC).
- Paginate with `--limit` up to 100; increase `max_pages` in script if needed.
- On network failure: retry once, then report the error clearly.

For deep analysis, fetch **metadata first**, then **markdown** for top papers. If markdown 404s, use abstract + arXiv fallback.

---

## Daily digest workflow

Copy and track:

```
Progress:
- [ ] Fetch daily papers (trending, limit 30–50)
- [ ] Cluster by theme
- [ ] Highlight top papers (upvotes + relevance)
- [ ] Write digest report
- [ ] Save report to resolved path (see below)
```

### Save report (required by default)

After writing the digest, **always save** the full report as a markdown file unless the user explicitly says not to.

**Resolve save path** in this priority order:

1. **User-specified path** in the prompt (absolute or relative to workspace), e.g. `保存到 docs/papers/2026-07-06.md`
2. **Project config** `.cursor/hf-papers-watch.json` → `report_path` (see [Report path config](#report-path-config))
3. **Default:** `{workspace}/reports/daily-papers/{YYYY-MM-DD}.md`

Rules:

- Create parent directories if missing (`mkdir -p` equivalent).
- Filename: `{YYYY-MM-DD}.md` for daily digest; `{YYYY-MM-DD}-{slug}.md` for domain deep dives.
- After saving, tell the user the **absolute path** and confirm success.
- Chat output can be a shorter summary; the file should contain the **full** report.

### Steps

1. **Fetch** today's (or requested date's) daily papers with `sort=trending`.
2. **Cluster** papers into 4–8 themes (e.g. LLM reasoning, VLA/robotics, diffusion, RAG, safety, training efficiency). A paper may appear in one primary theme.
3. **Rank** within each theme by upvotes; note submitter/org when notable.
4. **Summarize** each highlighted paper in 2–4 sentences: problem → method → result → why it matters.
5. **Synthesize** cross-cutting trends in a short "Today's landscape" paragraph.
6. **Deliver** using the report template below.

### User interest filter (optional)

If the user names domains or keywords (e.g. "我只关心 VLA 和 diffusion"):

- After fetching the full daily list, **filter and boost** papers matching those terms (title, summary, ai_summary).
- Add a dedicated **"Matches your interests"** section at the top with deeper mini-summaries.
- Still include a brief **"Other notable papers"** section so the digest stays complete.

### Daily digest report template

```markdown
# Daily Papers Digest — {DATE}

> Source: [Hugging Face Daily Papers](https://huggingface.co/papers) · {N} papers reviewed

## Executive summary
{3–5 sentences: dominant themes, standout work, what's heating up}

## Matches your interests
{Omit if no user filter specified}

| Paper | Theme | Upvotes | One-line takeaway |
|-------|-------|---------|-------------------|
| [{title}]({url}) | {theme} | {n} | {takeaway} |

## By theme

### {Theme 1}
**{Paper title}** · [{id}]({url}) · ↑{upvotes}
- **Problem:** ...
- **Approach:** ...
- **Results:** ...
- **Why care:** ...

### {Theme 2}
...

## Other notable papers
- [{title}]({url}) — {one line}

## Trend signals
- {Pattern 1 across multiple papers}
- {Pattern 2}

## Worth a deeper read
1. {Paper + reason}
2. {Paper + reason}
```

**Output preference:** For long digests (10+ papers), prefer a **Canvas** (read canvas skill) with themed sections and sortable tables. Still save the full markdown file to disk.

### Report path config

If `{workspace}/.cursor/hf-papers-watch.json` exists, read it before saving:

```json
{
  "report_path": "reports/daily-papers",
  "save_reports": true,
  "language": "zh"
}
```

| Field | Default | Description |
|-------|---------|-------------|
| `report_path` | `reports/daily-papers` | Directory for daily digests (relative to workspace) |
| `save_reports` | `true` | Set `false` to skip auto-save |
| `language` | match user | Report language hint |

Domain deep dives use `report_path` from the same file, or append `-watch` suffix if `domain_report_path` is set.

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
- [ ] Save report to resolved path (same rules as daily digest)
```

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
  "report_path": "reports/domain-watch/"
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
