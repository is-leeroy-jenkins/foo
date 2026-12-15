---
name: internet-archive
description: "Construct search expressions with optional media-type and collection filters, request selected metadata fields, and return decoded advanced-search results."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: InternetArchive
---

# internet-archive

## Purpose

Construct search expressions with optional media-type and collection filters, request selected metadata fields, and return decoded advanced-search results.

## Tools

- [`build_query.py`](scripts/build_query.py): Construct an advanced-search expression.
- [`fetch.py`](scripts/fetch.py): Search Internet Archive metadata.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch import fetch
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
