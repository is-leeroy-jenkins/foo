---
name: historical-weather
description: "Resolve a named location and retrieve daily and hourly historical weather variables for one calendar date through the Open-Meteo archive endpoint."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: HistoricalWeather
---

# historical-weather

## Purpose

Resolve a named location and retrieve daily and hourly historical weather variables for one calendar date through the Open-Meteo archive endpoint.

## Tools

- [`geocode_location.py`](scripts/geocode_location.py): Resolve a location using Open-Meteo geocoding.
- [`fetch_historical.py`](scripts/fetch_historical.py): Retrieve historical weather for one date.
- [`fetch.py`](scripts/fetch.py): Retrieve historical weather for a named location.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from datetime import date
from scripts.fetch import fetch

result = fetch( location='Washington, DC', date=date.fromisoformat( '2025-01-01' ) )
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
