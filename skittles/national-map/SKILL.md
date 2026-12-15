---
name: national-map
description: "Retrieve dataset metadata and product search results through TNMAccess v1, apply geographic and paging filters, and shape records with download and metadata URLs."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: USGSTheNationalMap
---

# national-map

## Purpose

Retrieve dataset metadata and product search results through TNMAccess v1, apply geographic and paging filters, and shape records with download and metadata URLs.

## Tools

- [`validate_bbox.py`](scripts/validate_bbox.py): Validate and serialize geographic bounds.
- [`coalesce_records.py`](scripts/coalesce_records.py): Extract dictionary records from a response.
- [`shape_dataset_rows.py`](scripts/shape_dataset_rows.py): Shape dataset metadata records.
- [`shape_product_rows.py`](scripts/shape_product_rows.py): Shape product metadata records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped TNM records.
- [`fetch_datasets.py`](scripts/fetch_datasets.py): Retrieve TNMAccess dataset metadata.
- [`fetch_products.py`](scripts/fetch_products.py): Search TNMAccess products.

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
