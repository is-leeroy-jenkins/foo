---
name: grokipedia
description: "Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: XAI_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Grokipedia
---

# grokipedia

## Purpose

Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator.

## Tools

- [`fetch_search.py`](scripts/fetch_search.py): Search Grokipedia pages.
- [`fetch_page.py`](scripts/fetch_page.py): Retrieve a Grokipedia page.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `XAI_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_search import fetch_search
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
