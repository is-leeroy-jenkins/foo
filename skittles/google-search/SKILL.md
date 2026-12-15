---
name: google-search
description: "Submit web or image search requests to the configured programmable search engine and retain the decoded provider payload without transforming search records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_API_KEY, GOOGLE_CSE_ID."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleSearch
---

# google-search

## Purpose

Submit web or image search requests to the configured programmable search engine and retain the decoded provider payload without transforming search records.

## Tools

- [`fetch.py`](scripts/fetch.py): Execute a Google Custom Search request.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_API_KEY`, `GOOGLE_CSE_ID`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch import fetch
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
