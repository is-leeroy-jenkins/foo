---
name: uv-index
description: "Retrieve EPA UV Index forecasts by ZIP code or city and state using encoded location paths, shape records and summarize the maximum finite UV value."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: UvIndex
---

# uv-index

## Purpose

Retrieve EPA UV Index forecasts by ZIP code or city and state using encoded location paths, shape records and summarize the maximum finite UV value.

## Tools

- [`shape_rows.py`](scripts/shape_rows.py): Shape provider records for display.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize UV forecast rows.
- [`fetch_daily_zip.py`](scripts/fetch_daily_zip.py): Retrieve daily UV forecasts by ZIP code.
- [`fetch_daily_city_state.py`](scripts/fetch_daily_city_state.py): Retrieve daily UV forecasts by city and state.
- [`fetch_hourly_zip.py`](scripts/fetch_hourly_zip.py): Retrieve hourly UV forecasts by ZIP code.
- [`fetch_hourly_city_state.py`](scripts/fetch_hourly_city_state.py): Retrieve hourly UV forecasts by city and state.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_daily_zip import fetch_daily_zip
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
