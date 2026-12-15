---
name: google-geocoding
description: "Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleGeocoding
---

# google-geocoding

## Purpose

Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters.

## Tools

- [`fetch_forward.py`](scripts/fetch_forward.py): Geocode an address or location query.
- [`fetch_reverse.py`](scripts/fetch_reverse.py): Reverse-geocode geographic coordinates.
- [`fetch_place.py`](scripts/fetch_place.py): Geocode a Google place identifier.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_forward import fetch_forward
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
