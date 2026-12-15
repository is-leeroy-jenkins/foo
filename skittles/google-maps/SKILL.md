---
name: google-maps
description: "Perform forward and reverse geocoding, validate postal address lines, and retrieve the first available route using configured Google credentials."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleMaps
---

# google-maps

## Purpose

Perform forward and reverse geocoding, validate postal address lines, and retrieve the first available route using configured Google credentials.

## Tools

- [`geocode_location.py`](scripts/geocode_location.py): Resolve an address to geographic coordinates.
- [`geocode_coordinates.py`](scripts/geocode_coordinates.py): Resolve geographic coordinates to an address.
- [`validate_address.py`](scripts/validate_address.py): Submit postal address lines for validation.
- [`request_directions.py`](scripts/request_directions.py): Retrieve directions between two locations.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.geocode_location import geocode_location
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
