---
name: gov-data
description: "Search GovInfo publications, retrieve package summaries, and list collection packages using the configured API key and provider pagination controls."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOVINFO_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GovData
---

# gov-data

## Purpose

Search GovInfo publications, retrieve package summaries, and list collection packages using the configured API key and provider pagination controls.

## Tools

- [`validate_sort_field.py`](scripts/validate_sort_field.py): Validate a GovInfo search sort field.
- [`validate_sort_order.py`](scripts/validate_sort_order.py): Validate a GovInfo search sort direction.
- [`fetch_search.py`](scripts/fetch_search.py): Search GovInfo publications.
- [`fetch_package_summary.py`](scripts/fetch_package_summary.py): Retrieve a GovInfo package summary.
- [`fetch_collection.py`](scripts/fetch_collection.py): Retrieve GovInfo collection packages.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOVINFO_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_search import fetch_search
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
