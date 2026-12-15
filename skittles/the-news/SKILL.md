---
name: the-news
description: "Construct endpoint-specific news queries using configured credentials and return decoded JSON for article searches, top news, grouped headlines, and source listings."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: THENEWSAPI_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: TheNews
---

# the-news

## Purpose

Construct endpoint-specific news queries using configured credentials and return decoded JSON for article searches, top news, grouped headlines, and source listings.

## Tools

- [`fetch.py`](scripts/fetch.py): Retrieve news articles, headlines, or sources.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `THENEWSAPI_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch import fetch
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
