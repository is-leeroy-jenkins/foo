---
name: global-imagery
description: "Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: NASA_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GlobalImagery
---

# global-imagery

## Purpose

Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata.

## Tools

- [`get_capabilities_url.py`](scripts/get_capabilities_url.py): Build a WMS capabilities URL.
- [`build_wms_url.py`](scripts/build_wms_url.py): Build a WMS map URL.
- [`fetch_wms_map.py`](scripts/fetch_wms_map.py): Download a GIBS map image.
- [`fetch_map_services.py`](scripts/fetch_map_services.py): Download the predefined global MODIS image.
- [`fetch_mercator_map.py`](scripts/fetch_mercator_map.py): Download the predefined Mercator Landsat image.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `NASA_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_wms_map import fetch_wms_map
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
