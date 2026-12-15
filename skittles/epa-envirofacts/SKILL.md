---
name: epa-envirofacts
description: "Retrieve supported EPA table records through path-based Envirofacts queries, apply optional state and facility filters, and package display-oriented records."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: EnviroFacts
---

# epa-envirofacts

## Purpose

Retrieve supported EPA table records through path-based Envirofacts queries, apply optional state and facility filters, and package display-oriented records.

## Tools

- [`validate_table_name.py`](scripts/validate_table_name.py): Validate an Envirofacts table name.
- [`resolve_table_path.py`](scripts/resolve_table_path.py): Construct an Envirofacts table query path.
- [`shape_rows.py`](scripts/shape_rows.py): Shape provider records for display.
- [`summarize_rows.py`](scripts/summarize_rows.py): Summarize shaped table records.
- [`fetch_table.py`](scripts/fetch_table.py): Retrieve a supported Envirofacts table.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_table import fetch_table
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
