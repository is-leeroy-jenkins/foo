---
name: usgs-science-base
description: "Search ScienceBase items or retrieve a single item, validate catalog paths and pagination, and package shaped metadata and raw records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: USGSScienceBase
---

# usgs-science-base

## Purpose

Search ScienceBase items or retrieve a single item, validate catalog paths and pagination, and package shaped metadata and raw records.

## Tools

- [`coalesce_records.py`](scripts/coalesce_records.py): Extract dictionary records from a response.
- [`shape_single_item.py`](scripts/shape_single_item.py): Shape a ScienceBase item.
- [`shape_item_rows.py`](scripts/shape_item_rows.py): Shape ScienceBase item records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped ScienceBase records.
- [`fetch_items.py`](scripts/fetch_items.py): Search ScienceBase catalog items.
- [`fetch_item.py`](scripts/fetch_item.py): Retrieve a single ScienceBase catalog item.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_items import fetch_items
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
