---
name: google-weather
description: "Geocode addresses through GoogleMaps and retrieve current conditions, hourly and daily forecasts, hourly history, or public weather alerts. Preserve the decoded provider object and request metadata while omitting the API key from returned parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_WEATHER_API_KEY, GOOGLE_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleWeather
---

# google-weather

## Purpose

Geocode addresses through GoogleMaps and retrieve current conditions, hourly and daily forecasts, hourly history, or public weather alerts. Preserve the decoded provider object and request metadata while omitting the API key from returned parameters.

## Tools

- [`resolve_coordinates.py`](scripts/resolve_coordinates.py): Resolve an address to coordinates.
- [`fetch_current.py`](scripts/fetch_current.py): Retrieve current weather conditions.
- [`fetch_hourly_forecast.py`](scripts/fetch_hourly_forecast.py): Retrieve an hourly weather forecast.
- [`fetch_daily_forecast.py`](scripts/fetch_daily_forecast.py): Retrieve a daily weather forecast.
- [`fetch_hourly_history.py`](scripts/fetch_hourly_history.py): Retrieve historical hourly weather.
- [`fetch_alerts.py`](scripts/fetch_alerts.py): Retrieve public weather alerts.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_WEATHER_API_KEY`, `GOOGLE_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_current import fetch_current
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
