---
name: climate-data
description: "Search NCEI datasets and retrieve climate data through separate search and data endpoints, validate time intervals and pagination, and shape decoded records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: ClimateData
---

# climate-data

## Purpose

Search NCEI datasets and retrieve climate data through separate search and data endpoints, validate time intervals and pagination, and shape decoded records.

## Tools

- [`validate_date_range.py`](scripts/validate_date_range.py): Validate a climate observation date range.
- [`coalesce_records.py`](scripts/coalesce_records.py): Extract dictionary records from a response.
- [`shape_dataset_rows.py`](scripts/shape_dataset_rows.py): Shape climate dataset metadata.
- [`shape_data_rows.py`](scripts/shape_data_rows.py): Shape climate data records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped climate records.
- [`fetch_datasets.py`](scripts/fetch_datasets.py): Search NCEI climate datasets.
- [`fetch_data.py`](scripts/fetch_data.py): Retrieve NCEI climate observations.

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
