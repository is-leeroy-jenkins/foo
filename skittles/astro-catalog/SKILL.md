---
name: astro-catalog
description: "Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: AstroCatalog
---

# astro-catalog

## Purpose

Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations.

## Tools

- [`normalize_attribute_path.py`](scripts/normalize_attribute_path.py): Assemble a legacy attribute path.
- [`parse_argument.py`](scripts/parse_argument.py): Parse provider argument text.
- [`serialize_table.py`](scripts/serialize_table.py): Serialize an Astropy catalog table.
- [`fetch_object.py`](scripts/fetch_object.py): Query an astronomical object by name.
- [`cone_search.py`](scripts/cone_search.py): Query an astronomical coordinate cone.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_object import fetch_object
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
