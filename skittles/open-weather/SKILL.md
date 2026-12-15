---
name: open-weather
description: "Resolve locations through Open-Meteo geocoding and retrieve current, hourly, or daily weather variables using configured measurement units."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenWeather
---

# open-weather

## Purpose

Resolve locations through Open-Meteo geocoding and retrieve current, hourly, or daily weather variables using configured measurement units.

## Tools

- [`geocode_location.py`](scripts/geocode_location.py): Resolve a location using Open-Meteo geocoding.
- [`fetch_current.py`](scripts/fetch_current.py): Retrieve current weather by coordinates.
- [`fetch_hourly.py`](scripts/fetch_hourly.py): Retrieve hourly weather by coordinates.
- [`fetch_daily.py`](scripts/fetch_daily.py): Retrieve daily weather by coordinates.
- [`fetch.py`](scripts/fetch.py): Retrieve weather for a named location.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.geocode_location import geocode_location
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
