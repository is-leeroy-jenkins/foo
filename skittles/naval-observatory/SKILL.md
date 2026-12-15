---
name: naval-observatory
description: "Validate the observation date, time, and geographic coordinates, retrieve celestial-navigation data, and package the provider response with the submitted parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: NavalObservatory
---

# naval-observatory

## Purpose

Validate the observation date, time, and geographic coordinates, retrieve celestial-navigation data, and package the provider response with the submitted parameters.

## Tools

- [`validate_date.py`](scripts/validate_date.py): Validate an observation date.
- [`validate_time.py`](scripts/validate_time.py): Validate an observation time.
- [`validate_coordinates.py`](scripts/validate_coordinates.py): Validate geographic coordinates.
- [`fetch_celnav.py`](scripts/fetch_celnav.py): Retrieve celestial-navigation data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_celnav import fetch_celnav
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
