---
name: astro-query
description: "Use Astroquery Simbad to retrieve object records, alternate identifiers, and sky regions, converting returned Astropy table cells to strings."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: AstroQuery
---

# astro-query

## Purpose

Use Astroquery Simbad to retrieve object records, alternate identifiers, and sky regions, converting returned Astropy table cells to strings.

## Tools

- [`table_to_records.py`](scripts/table_to_records.py): Convert an Astropy table to text records.
- [`object_search.py`](scripts/object_search.py): Retrieve SIMBAD object records.
- [`object_ids.py`](scripts/object_ids.py): Retrieve alternate SIMBAD identifiers.
- [`region_search.py`](scripts/region_search.py): Retrieve SIMBAD objects in a sky region.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.object_search import object_search
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
