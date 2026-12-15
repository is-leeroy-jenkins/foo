---
name: nearby-objects
description: "Retrieve close approaches, small-body object details, human-accessible target summaries and individual objects, and fireball observations through JPL SSD endpoints."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: NearbyObjects
---

# nearby-objects

## Purpose

Retrieve close approaches, small-body object details, human-accessible target summaries and individual objects, and fireball observations through JPL SSD endpoints.

## Tools

- [`validate_nhats_options.py`](scripts/validate_nhats_options.py): Validate NHATS mission filters.
- [`fetch_close_approaches.py`](scripts/fetch_close_approaches.py): Retrieve small-body close approaches.
- [`fetch_object_lookup.py`](scripts/fetch_object_lookup.py): Retrieve small-body object details.
- [`fetch_nhats_summary.py`](scripts/fetch_nhats_summary.py): Retrieve human-accessible target summaries.
- [`fetch_nhats_object.py`](scripts/fetch_nhats_object.py): Retrieve accessibility data for a designated object.
- [`fetch_fireballs.py`](scripts/fetch_fireballs.py): Retrieve fireball observations.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_close_approaches import fetch_close_approaches
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
