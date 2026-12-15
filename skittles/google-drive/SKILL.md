---
name: google-drive
description: "Construct and invoke LangChain GoogleDriveRetriever using configured credential paths, query templates, folder and MIME filters, and document or snippet mode."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: GOOGLE_DRIVE_FOLDER_ID, GOOGLE_ACCOUNT_CREDENTIALS, GOOGLE_DRIVE_TOKEN_PATH."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: GoogleDrive
---

# google-drive

## Purpose

Construct and invoke LangChain GoogleDriveRetriever using configured credential paths, query templates, folder and MIME filters, and document or snippet mode.

## Tools

- [`mime_options.py`](scripts/mime_options.py): Return MIME filter options.
- [`template_options.py`](scripts/template_options.py): Return Drive query templates.
- [`mode_options.py`](scripts/mode_options.py): Return retrieval mode options.
- [`fetch.py`](scripts/fetch.py): Retrieve matching Google Drive documents.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `GOOGLE_DRIVE_FOLDER_ID`, `GOOGLE_ACCOUNT_CREDENTIALS`, `GOOGLE_DRIVE_TOKEN_PATH`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch import fetch
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
