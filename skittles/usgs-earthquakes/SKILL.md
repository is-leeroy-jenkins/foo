---
name: usgs-earthquakes
description: "Retrieve predefined earthquake summary feeds or filtered FDSN event searches, shape GeoJSON features into rows, and package raw data and summary statistics."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: USGSEarthquakes
---

# usgs-earthquakes

## Purpose

Retrieve predefined earthquake summary feeds or filtered FDSN event searches, shape GeoJSON features into rows, and package raw data and summary statistics.

## Tools

- [`validate_feed.py`](scripts/validate_feed.py): Validate a predefined feed filename.
- [`validate_magnitude.py`](scripts/validate_magnitude.py): Validate an earthquake magnitude filter.
- [`epoch_millis_to_iso.py`](scripts/epoch_millis_to_iso.py): Convert an epoch timestamp to UTC ISO text.
- [`shape_feature_rows.py`](scripts/shape_feature_rows.py): Shape earthquake GeoJSON features.
- [`summarize_features.py`](scripts/summarize_features.py): Summarize shaped earthquake rows.
- [`fetch_feed.py`](scripts/fetch_feed.py): Retrieve a predefined earthquake feed.
- [`fetch_search.py`](scripts/fetch_search.py): Search USGS earthquake events.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_feed import fetch_feed
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
