---
name: global-health
description: "Retrieve the WHO indicator metadata registry page or query the configured GHO API endpoint, decoding JSON responses and retaining non-JSON content as HTML or text."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: WHO_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GlobalHealthData
---

# global-health

## Purpose

Retrieve the WHO indicator metadata registry page or query the configured GHO API endpoint, decoding JSON responses and retaining non-JSON content as HTML or text.

## Tools

- [`normalize_query_path.py`](scripts/normalize_query_path.py): Normalize a relative GHO query path.
- [`fetch_indicator_registry.py`](scripts/fetch_indicator_registry.py): Retrieve the WHO indicator metadata registry.
- [`fetch_athena.py`](scripts/fetch_athena.py): Retrieve GHO API data using a relative path.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `WHO_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_indicator_registry import fetch_indicator_registry
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
