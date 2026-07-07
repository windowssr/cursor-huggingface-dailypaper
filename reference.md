# Hugging Face Papers API Reference

Base URL: `https://huggingface.co`

Read endpoints are public; no token required.

## Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /api/daily_papers` | Daily curated feed |
| `GET /api/papers/search?q=` | Hybrid semantic + keyword search |
| `GET /api/papers/{id}` | Structured metadata |
| `GET /papers/{id}.md` | Full paper as markdown (when available) |
| `GET /api/models?filter=arxiv:{id}` | Linked models |
| `GET /api/datasets?filter=arxiv:{id}` | Linked datasets |
| `GET /api/spaces?filter=arxiv:{id}` | Linked Spaces |

## Download sources (important)

Hugging Face **does not provide a PDF download API**. Papers on hf.co/papers are indexed from arXiv.

| Format | Provider | URL |
|--------|----------|-----|
| PDF | arXiv | `https://arxiv.org/pdf/{id}.pdf` |
| Markdown | Hugging Face | `https://huggingface.co/papers/{id}.md` |
| Metadata | Hugging Face | `https://huggingface.co/api/papers/{id}` |
| Abstract page | arXiv | `https://arxiv.org/abs/{id}` |

Markdown on HF depends on arXiv HTML existing; otherwise 404 and fall back to PDF/abstract.

## Daily papers query parameters

| Param | Example | Notes |
|-------|---------|-------|
| `date` | `2026-07-06` | RFC 3339 full date |
| `week` | `2026-W27` | ISO week |
| `month` | `2026-07` | Calendar month |
| `p` | `0` | Page index (0-based) |
| `limit` | `50` | 1–100 |
| `sort` | `publishedAt` | **`publishedAt`** for that day's submissions; **`trending`** = global all-time hot list (wrong for daily digest) |
| `submitter` | `username` | Filter by submitter |

## Search query parameters

| Param | Example | Notes |
|-------|---------|-------|
| `q` | `vision language model` | Max 250 chars |
| `limit` | `30` | 1–120 |

## Response fields (typical)

- `title`, `authors`, `summary`, `ai_summary`
- `publishedAt`, `submittedOnDailyAt`
- `paperUpvotes` / `upvotes`
- `githubRepo`, `projectPage`
- Linked HF artifacts via filter endpoints above

## Fallback chain

1. `/api/papers/{id}` for metadata + abstract
2. `/papers/{id}.md` for full text
3. `https://arxiv.org/pdf/{id}.pdf` for original PDF
4. `https://arxiv.org/abs/{id}` for abstract page

## Script usage

```bash
python scripts/fetch_papers.py daily --date 2026-07-07 --sort publishedAt --limit 50
```

**Do not use `sort=trending` for daily digest** — it returns old high-upvote papers (e.g. SkillOpt, LlamaFactory), not that day's submissions. The script filters by `submittedOnDailyAt` when a date is set.

```bash
python scripts/fetch_papers.py daily --week 2026-W27 --limit 30
python scripts/fetch_papers.py search "embodied AI robot" --limit 20
python scripts/fetch_papers.py metadata 2606.29526
python scripts/fetch_papers.py markdown 2606.29526

# Download single paper (PDF from arXiv + markdown from HF)
python scripts/fetch_papers.py download 2606.29526 -o papers --format both

# Download today's daily papers as PDFs
python scripts/fetch_papers.py download-daily --date 2026-07-07 -o hf-papers/downloads/daily --format pdf --limit 20
```

Uses Python 3 stdlib only; no pip install required.
