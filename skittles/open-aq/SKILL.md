---
name: open-aq
description: "Retrieve country, provider, parameter, location, and latest-measurement resources through OpenAQ v3, validate geographic and pagination arguments, and package shaped records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: OPENAQ_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenAQ
---

# open-aq

## Purpose

Retrieve country, provider, parameter, location, and latest-measurement resources through OpenAQ v3, validate geographic and pagination arguments, and package shaped records.

## Tools

- [`validate_coordinates.py`](scripts/validate_coordinates.py): Validate and serialize a coordinate pair.
- [`validate_radius.py`](scripts/validate_radius.py): Validate the geographic search radius.
- [`coalesce_results.py`](scripts/coalesce_results.py): Extract OpenAQ result objects.
- [`shape_resource_rows.py`](scripts/shape_resource_rows.py): Shape OpenAQ resource metadata.
- [`shape_location_rows.py`](scripts/shape_location_rows.py): Shape monitoring location records.
- [`shape_latest_rows.py`](scripts/shape_latest_rows.py): Shape latest measurement records.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped OpenAQ records.
- [`fetch_countries.py`](scripts/fetch_countries.py): Retrieve OpenAQ country resources.
- [`fetch_providers.py`](scripts/fetch_providers.py): Retrieve OpenAQ providers.
- [`fetch_parameters.py`](scripts/fetch_parameters.py): Retrieve OpenAQ parameters.
- [`fetch_parameter_latest.py`](scripts/fetch_parameter_latest.py): Retrieve latest measurements by parameter.
- [`fetch_locations.py`](scripts/fetch_locations.py): Retrieve OpenAQ monitoring locations.
- [`fetch_latest.py`](scripts/fetch_latest.py): Retrieve latest measurements by location.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `OPENAQ_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_countries import fetch_countries
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
