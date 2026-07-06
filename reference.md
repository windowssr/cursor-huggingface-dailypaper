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

## Daily papers query parameters

| Param | Example | Notes |
|-------|---------|-------|
| `date` | `2026-07-06` | RFC 3339 full date |
| `week` | `2026-W27` | ISO week |
| `month` | `2026-07` | Calendar month |
| `p` | `0` | Page index (0-based) |
| `limit` | `50` | 1–100 |
| `sort` | `trending` | `trending` or `publishedAt` |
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
3. `https://arxiv.org/abs/{id}` or PDF if HF content is thin

## Script usage

```bash
python scripts/fetch_papers.py daily --date 2026-07-06 --sort trending --limit 50
python scripts/fetch_papers.py daily --week 2026-W27 --limit 30
python scripts/fetch_papers.py search "embodied AI robot" --limit 20
python scripts/fetch_papers.py metadata 2606.29526
python scripts/fetch_papers.py markdown 2606.29526
```

Uses Python 3 stdlib only; no pip install required.
