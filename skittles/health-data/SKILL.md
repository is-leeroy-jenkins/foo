---
name: health-data
description: "Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: HEALTHDATA_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: HealthData
---

# health-data

## Purpose

Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present.

## Tools

- [`normalize_domain.py`](scripts/normalize_domain.py): Normalize a portal domain.
- [`normalize_dataset_id.py`](scripts/normalize_dataset_id.py): Normalize a dataset identifier.
- [`fetch_metadata.py`](scripts/fetch_metadata.py): Retrieve dataset metadata.
- [`fetch_rows.py`](scripts/fetch_rows.py): Retrieve dataset rows.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `HEALTHDATA_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_metadata import fetch_metadata
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
