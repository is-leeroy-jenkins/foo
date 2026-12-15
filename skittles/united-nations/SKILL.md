---
name: united-nations
description: "Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: UnitedNations
---

# united-nations

## Purpose

Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text.

## Tools

- [`normalize_query_path.py`](scripts/normalize_query_path.py): Normalize a relative resource path.
- [`fetch_datasets.py`](scripts/fetch_datasets.py): Retrieve content from the configured UNdata catalog URL.
- [`fetch_sdmx_query.py`](scripts/fetch_sdmx_query.py): Retrieve content using an appended UNdata query path.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_datasets import fetch_datasets
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
