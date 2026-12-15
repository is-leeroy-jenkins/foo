---
name: space-weather
description: "Map supported space-weather operations to DONKI endpoints, apply endpoint-specific filters, and package decoded event or notification data without exposing the API key in returned parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: NASA_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: SpaceWeather
---

# space-weather

## Purpose

Map supported space-weather operations to DONKI endpoints, apply endpoint-specific filters, and package decoded event or notification data without exposing the API key in returned parameters.

## Tools

- [`fetch_endpoint.py`](scripts/fetch_endpoint.py): Retrieve a DONKI endpoint response.
- [`fetch.py`](scripts/fetch.py): Dispatch a DONKI retrieval operation.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `NASA_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_endpoint import fetch_endpoint
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
