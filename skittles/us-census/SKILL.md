---
name: us-census
description: "Retrieve dataset variable metadata and geographic data tables, applying variable selection and optional predicates and converting tabular JSON to column names and row dictionaries."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: CENSUS_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: CensusData
---

# us-census

## Purpose

Retrieve dataset variable metadata and geographic data tables, applying variable selection and optional predicates and converting tabular JSON to column names and row dictionaries.

## Tools

- [`normalize_fields.py`](scripts/normalize_fields.py): Parse Census variable selection.
- [`parse_predicates.py`](scripts/parse_predicates.py): Parse additional Census predicates.
- [`shape_table.py`](scripts/shape_table.py): Convert Census table rows to records.
- [`fetch_variables.py`](scripts/fetch_variables.py): Retrieve Census variable metadata.
- [`fetch_data.py`](scripts/fetch_data.py): Retrieve Census geographic data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `CENSUS_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_variables import fetch_variables
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
