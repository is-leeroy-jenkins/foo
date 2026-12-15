---
name: eo-net
description: "Retrieve NASA EONET v3 event and category records using optional source, category, status, date and bounding-box filters, then shape and summarize records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: EoNet
---

# eo-net

## Purpose

Retrieve NASA EONET v3 event and category records using optional source, category, status, date and bounding-box filters, then shape and summarize records.

## Tools

- [`validate_bbox.py`](scripts/validate_bbox.py): Validate and serialize EONET bounding coordinates.
- [`validate_date_pair.py`](scripts/validate_date_pair.py): Validate optional EONET date bounds.
- [`shape_event_rows.py`](scripts/shape_event_rows.py): Shape EONET natural-event records.
- [`shape_category_rows.py`](scripts/shape_category_rows.py): Shape EONET category records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped EONET records.
- [`fetch_events.py`](scripts/fetch_events.py): Retrieve EONET natural events.
- [`fetch_categories.py`](scripts/fetch_categories.py): Retrieve EONET event categories.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_events import fetch_events
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
