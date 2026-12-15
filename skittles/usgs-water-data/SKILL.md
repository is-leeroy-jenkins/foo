---
name: usgs-water-data
description: "Retrieve monitoring locations, time-series metadata, and latest continuous or daily observations through collection items endpoints, shape records, and package summaries and raw responses."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: USGS_WATERDATA_API_KEY, USGS_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: USGSWaterData
---

# usgs-water-data

## Purpose

Retrieve monitoring locations, time-series metadata, and latest continuous or daily observations through collection items endpoints, shape records, and package summaries and raw responses.

## Tools

- [`validate_collection.py`](scripts/validate_collection.py): Validate an OGC collection identifier.
- [`validate_parameter_code.py`](scripts/validate_parameter_code.py): Validate an optional parameter code.
- [`coalesce_records.py`](scripts/coalesce_records.py): Extract dictionary records from a response.
- [`shape_monitoring_locations.py`](scripts/shape_monitoring_locations.py): Shape monitoring location records.
- [`shape_time_series_metadata.py`](scripts/shape_time_series_metadata.py): Shape time-series metadata records.
- [`shape_latest_values.py`](scripts/shape_latest_values.py): Shape latest observation records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped water data rows.
- [`fetch_monitoring_locations.py`](scripts/fetch_monitoring_locations.py): Retrieve monitoring locations.
- [`fetch_time_series_metadata.py`](scripts/fetch_time_series_metadata.py): Retrieve time-series metadata.
- [`fetch_latest_continuous.py`](scripts/fetch_latest_continuous.py): Retrieve latest continuous observations.
- [`fetch_latest_daily.py`](scripts/fetch_latest_daily.py): Retrieve latest daily observations.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `USGS_WATERDATA_API_KEY`, `USGS_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_monitoring_locations import fetch_monitoring_locations
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
