---
name: star-chart
description: "Resolve named astronomical objects through the XML search endpoint and construct interactive or static chart URLs with configurable imagery and overlays."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: StarChart
---

# star-chart

## Purpose

Resolve named astronomical objects through the XML search endpoint and construct interactive or static chart URLs with configurable imagery and overlays.

## Tools

- [`search_object.py`](scripts/search_object.py): Search for an astronomical object.
- [`fetch_object_chart.py`](scripts/fetch_object_chart.py): Construct an interactive object chart and search for the object.
- [`fetch_coordinate_chart.py`](scripts/fetch_coordinate_chart.py): Construct an interactive coordinate chart URL.
- [`fetch_static_chart.py`](scripts/fetch_static_chart.py): Construct a static chart image URL.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.search_object import search_object
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
