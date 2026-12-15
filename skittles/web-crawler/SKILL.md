---
name: web-crawler
description: "Extends WebFetcher with optional Playwright rendering, per-page extraction, and breadth-first link traversal governed by page and depth limits."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: WebCrawler
---

# web-crawler

## Purpose

Extends WebFetcher with optional Playwright rendering, per-page extraction, and breadth-first link traversal governed by page and depth limits.

## Tools

- [`fetch.py`](scripts/fetch.py): Retrieve a page using HTTP or Chromium.
- [`render_with_playwright.py`](scripts/render_with_playwright.py): Render a web page using Chromium.
- [`scrape_page.py`](scripts/scrape_page.py): Retrieve and extract a single page.
- [`crawl.py`](scripts/crawl.py): Traverse and extract linked pages.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`. For browser rendering, install Chromium with `python -m playwright install chromium`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.crawl import crawl

result = crawl( seed_url='https://example.com', max_pages=1 )
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
