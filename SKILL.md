---
name: bocha-search
description: Search the web using Bocha Web Search API and return structured results including web pages and images. Use when the user mentions bocha, web search, searching the internet, or needs to retrieve and summarize online information with optional time range filtering.
---

# Bocha Web Search

Calls [Bocha Web Search API](https://open.bocha.cn) to search the web by keyword with optional time range, returning structured results (title, URL, summary, publish date).

## Prerequisites

1. Environment variable `BOCHA_API_KEY` must be set (get it from [Bocha AI](https://open.bocha.cn) > API KEY). Alternatively, create a `.env` file in the skill root (see `.env.example`).
2. Install dependencies: `pip install -r requirements.txt`

## Workflow

### Step 1: Extract parameters from user request

| Param | Required | Description |
|-------|:--------:|-------------|
| `query` | Yes | Search keywords |
| `freshness` | No | Time range. Default `noLimit`. Values: `noLimit`, `oneDay`, `oneWeek`, `oneMonth`, `oneYear`, `YYYY-MM-DD..YYYY-MM-DD`, `YYYY-MM-DD` |
| `summary` | No | Return text summary. Default: enabled |
| `count` | No | Result count, 1-50. Default 10 |

Use `noLimit` when user does not specify a time range (the search algorithm optimizes automatically).

### Step 2: Run search

```bash
python scripts/bocha_search.py --query "keywords" --summary --freshness "noLimit" --count 10
```

Optional filters:
- `--include "domain1|domain2"` — restrict to specific sites
- `--exclude "domain1|domain2"` — exclude specific sites
- `--raw` — output raw JSON instead of formatted text

### Step 3: Present results

Format each result as:

```
### Search results: "{query}"

1. **[Title](url)**
   - Summary: ...
   - Source: siteName | Published: YYYY-MM-DD

2. **[Title](url)**
   - Summary: ...
   - Source: siteName | Published: YYYY-MM-DD
```

### Step 4: Handle errors

| Code | Cause | Action |
|:----:|-------|--------|
| 400 | Missing params | Check `BOCHA_API_KEY` env var |
| 401 | Invalid key | Re-obtain from https://open.bocha.cn |
| 403 | Insufficient balance | Top up at https://open.bochaai.com |
| 429 | Rate limited | Retry later |
| 500 | Server error | Retry later |

## Additional resources

- For full API response schema, see [reference.md](reference.md)
- For usage examples (CLI & Python SDK), see [examples.md](examples.md)
