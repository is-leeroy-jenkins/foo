---
name: star-map
description: "Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: StarMap
---

# star-map

## Purpose

Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats.

## Tools

- [`extract_links.py`](scripts/extract_links.py): Extract image-format links from HTML.
- [`fetch_object_link.py`](scripts/fetch_object_link.py): Retrieve an interactive object map page.
- [`fetch_coordinate_link.py`](scripts/fetch_coordinate_link.py): Retrieve an interactive coordinate map page.
- [`fetch_snapshot.py`](scripts/fetch_snapshot.py): Retrieve snapshot image links.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_object_link import fetch_object_link
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
