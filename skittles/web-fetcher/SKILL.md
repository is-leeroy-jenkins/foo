---
name: web-fetcher
description: "Fetches web pages over HTTP and exposes text conversion, URL resolution, link discovery, structured extraction, and function-schema construction."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: WebFetcher
---

# web-fetcher

## Purpose

Fetches web pages over HTTP and exposes text conversion, URL resolution, link discovery, structured extraction, and function-schema construction.

## Tools

- [`fetch.py`](scripts/fetch.py): Retrieve a web page over HTTP.
- [`html_to_text.py`](scripts/html_to_text.py): Convert HTML into plain text.
- [`coerce_items.py`](scripts/coerce_items.py): Convert extraction values into strings.
- [`extract_title.py`](scripts/extract_title.py): Extract the HTML page title.
- [`truncate_text.py`](scripts/truncate_text.py): Limit text to a character count.
- [`normalize_url.py`](scripts/normalize_url.py): Resolve a hyperlink to an HTTP URL.
- [`same_domain.py`](scripts/same_domain.py): Compare the network locations of two URLs.
- [`extract_links.py`](scripts/extract_links.py): Extract unique page hyperlinks.
- [`extract_structured_data.py`](scripts/extract_structured_data.py): Extract selected HTML element groups.
- [`scrape_paragraphs.py`](scripts/scrape_paragraphs.py): Extract paragraphs from a web page.
- [`scrape_lists.py`](scripts/scrape_lists.py): Extract lists from a web page.
- [`scrape_tables.py`](scripts/scrape_tables.py): Extract tables from a web page.
- [`scrape_articles.py`](scripts/scrape_articles.py): Extract articles from a web page.
- [`scrape_headings.py`](scripts/scrape_headings.py): Extract headings from a web page.
- [`scrape_divisions.py`](scripts/scrape_divisions.py): Extract divisions from a web page.
- [`scrape_sections.py`](scripts/scrape_sections.py): Extract sections from a web page.
- [`scrape_blockquotes.py`](scripts/scrape_blockquotes.py): Extract blockquotes from a web page.
- [`scrape_hyperlinks.py`](scripts/scrape_hyperlinks.py): Extract hyperlinks from a web page.
- [`scrape_images.py`](scripts/scrape_images.py): Extract images from a web page.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch import fetch

result = fetch( url='https://example.com' )
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
