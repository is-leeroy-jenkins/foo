---
name: open-sky
description: "Retrieve aircraft state vectors, historical aircraft flights, airport arrivals and departures, and aircraft tracks through OpenSky API endpoints, using OAuth2 client credentials when configured and shaping provider responses into dictionaries."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: OPENSKY_API_CLIENT_ID, OPENSKY_API_CLIENT_SECRET, OPENSKY_API_CREDENTIALS."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenSky
---

# open-sky

## Purpose

Retrieve aircraft state vectors, historical aircraft flights, airport arrivals and departures, and aircraft tracks through OpenSky API endpoints, using OAuth2 client credentials when configured and shaping provider responses into dictionaries.

## Tools

- [`validate_icao24.py`](scripts/validate_icao24.py): Validate an aircraft address.
- [`validate_airport.py`](scripts/validate_airport.py): Validate an airport code.
- [`validate_time_range.py`](scripts/validate_time_range.py): Validate a flight query interval.
- [`validate_bbox.py`](scripts/validate_bbox.py): Validate a geographic bounding box.
- [`normalize_states.py`](scripts/normalize_states.py): Shape OpenSky aircraft state vectors.
- [`normalize_flights.py`](scripts/normalize_flights.py): Shape OpenSky flight records.
- [`normalize_track.py`](scripts/normalize_track.py): Shape an OpenSky aircraft track.
- [`fetch_states.py`](scripts/fetch_states.py): Retrieve OpenSky aircraft state vectors.
- [`fetch_flights_aircraft.py`](scripts/fetch_flights_aircraft.py): Retrieve historical flights for an aircraft.
- [`fetch_arrivals_airport.py`](scripts/fetch_arrivals_airport.py): Retrieve historical arrivals at an airport.
- [`fetch_departures_airport.py`](scripts/fetch_departures_airport.py): Retrieve historical departures from an airport.
- [`fetch_track_aircraft.py`](scripts/fetch_track_aircraft.py): Retrieve an aircraft track.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `OPENSKY_API_CLIENT_ID`, `OPENSKY_API_CLIENT_SECRET`, `OPENSKY_API_CREDENTIALS`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_states import fetch_states
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
