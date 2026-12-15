---
name: tides-and-currents
description: "Retrieve station metadata, water-level observations, or tide predictions using NOAA metadata and data endpoints, validated station and date arguments, and selectable datum, units and time zone."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: TidesAndCurrents
---

# tides-and-currents

## Purpose

Retrieve station metadata, water-level observations, or tide predictions using NOAA metadata and data endpoints, validated station and date arguments, and selectable datum, units and time zone.

## Tools

- [`validate_station_id.py`](scripts/validate_station_id.py): Validate a NOAA station identifier.
- [`validate_date_range.py`](scripts/validate_date_range.py): Validate a NOAA calendar date interval.
- [`validate_datum.py`](scripts/validate_datum.py): Validate the vertical datum.
- [`validate_interval.py`](scripts/validate_interval.py): Validate the prediction interval.
- [`shape_station_rows.py`](scripts/shape_station_rows.py): Shape NOAA station metadata.
- [`shape_data_rows.py`](scripts/shape_data_rows.py): Shape observations or predictions.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped NOAA records.
- [`fetch_station.py`](scripts/fetch_station.py): Retrieve NOAA station metadata.
- [`fetch_water_level.py`](scripts/fetch_water_level.py): Retrieve water-level observations.
- [`fetch_tide_predictions.py`](scripts/fetch_tide_predictions.py): Retrieve tide predictions.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_station import fetch_station
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
