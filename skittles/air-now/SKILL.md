---
name: air-now
description: "Retrieve current air-quality observations or forecasts by ZIP code or geographic coordinates, shape AQI records, and summarize maximum AQI while excluding the API key from returned parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: AIRNOW_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: AirNow
---

# air-now

## Purpose

Retrieve current air-quality observations or forecasts by ZIP code or geographic coordinates, shape AQI records, and summarize maximum AQI while excluding the API key from returned parameters.

## Tools

- [`shape_rows.py`](scripts/shape_rows.py): Shape AirNow observation or forecast records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize air-quality rows.
- [`fetch_current_zip.py`](scripts/fetch_current_zip.py): Retrieve current observations by ZIP code.
- [`fetch_current_latlon.py`](scripts/fetch_current_latlon.py): Retrieve current observations by coordinates.
- [`fetch_forecast_zip.py`](scripts/fetch_forecast_zip.py): Retrieve forecasts by ZIP code.
- [`fetch_forecast_latlon.py`](scripts/fetch_forecast_latlon.py): Retrieve forecasts by coordinates.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `AIRNOW_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_current_zip import fetch_current_zip

result = fetch_current_zip( zip_code='20001' )
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
