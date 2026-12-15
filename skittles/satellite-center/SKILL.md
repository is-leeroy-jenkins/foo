---
name: satellite-center
description: "Retrieve observatory and ground-station inventories through SscWs and spacecraft location data through the SSC REST service, retaining the returned dictionaries and checking reported provider status."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: SatelliteCenter
---

# satellite-center

## Purpose

Retrieve observatory and ground-station inventories through SscWs and spacecraft location data through the SSC REST service, retaining the returned dictionaries and checking reported provider status.

## Tools

- [`fetch_observatories.py`](scripts/fetch_observatories.py): Retrieve the spacecraft observatory inventory.
- [`fetch_ground_stations.py`](scripts/fetch_ground_stations.py): Retrieve the ground-station inventory.
- [`fetch_locations.py`](scripts/fetch_locations.py): Retrieve spacecraft location data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_observatories import fetch_observatories
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
