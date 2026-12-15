---
name: earth-observatory
description: "Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA EONET v3 API, packaging the selected collection with request metadata."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: EarthObservatory
---

# earth-observatory

## Purpose

Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA EONET v3 API, packaging the selected collection with request metadata.

## Tools

- [`fetch_events.py`](scripts/fetch_events.py): Retrieve natural events.
- [`fetch_categories.py`](scripts/fetch_categories.py): Retrieve event categories.
- [`fetch_sources.py`](scripts/fetch_sources.py): Retrieve event sources.
- [`fetch_layers.py`](scripts/fetch_layers.py): Retrieve imagery-layer metadata.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_events import fetch_events
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
