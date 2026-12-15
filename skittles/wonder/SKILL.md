---
name: wonder
description: "Build local XML request templates for CDC WONDER datasets and submit caller-supplied XML as form data to the configured datarequest endpoint."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Wonder
---

# wonder

## Purpose

Build local XML request templates for CDC WONDER datasets and submit caller-supplied XML as form data to the configured datarequest endpoint.

## Tools

- [`normalize_dataset_id.py`](scripts/normalize_dataset_id.py): Validate a CDC WONDER dataset identifier.
- [`build_template.py`](scripts/build_template.py): Build a local XML request template.
- [`fetch_template.py`](scripts/fetch_template.py): Package a local CDC WONDER request template.
- [`submit_query.py`](scripts/submit_query.py): Submit a CDC WONDER XML query.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_template import fetch_template
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
