---
name: world-population
description: "Request the configured WorldPop REST catalog, catalog search, or relative asset endpoint and retain JSON or textual content with response metadata."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: WorldPopulation
---

# world-population

## Purpose

Request the configured WorldPop REST catalog, catalog search, or relative asset endpoint and retain JSON or textual content with response metadata.

## Tools

- [`normalize_asset_path.py`](scripts/normalize_asset_path.py): Normalize a relative resource path.
- [`fetch_catalog.py`](scripts/fetch_catalog.py): Retrieve WorldPop REST catalog content.
- [`search_catalog.py`](scripts/search_catalog.py): Search the configured WorldPop catalog.
- [`fetch_raster_metadata.py`](scripts/fetch_raster_metadata.py): Retrieve content for a relative raster asset path.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_catalog import fetch_catalog
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
