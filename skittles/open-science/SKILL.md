---
name: open-science
description: "Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: OpenScience
---

# open-science

## Purpose

Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters.

## Tools

- [`validate_format.py`](scripts/validate_format.py): Validate the requested output format.
- [`coerce_response.py`](scripts/coerce_response.py): Decode an OSDR HTTP response.
- [`fetch_dataset.py`](scripts/fetch_dataset.py): Retrieve a dataset by accession.
- [`fetch_metadata.py`](scripts/fetch_metadata.py): Retrieve dataset metadata.
- [`fetch_assays.py`](scripts/fetch_assays.py): Retrieve assay information.
- [`fetch_data.py`](scripts/fetch_data.py): Retrieve OSDR data.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_dataset import fetch_dataset
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
