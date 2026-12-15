---
name: us-congress
description: "Retrieve Congress records, bills, laws, and committee reports through the Congress.gov v3 API, with pagination, type filters, and individual record identifiers."
license: MIT
compatibility: "Python 3.11 or compatible; install requirements.txt. Network access for retrieval operations. Configure applicable environment variables: CONGRESS_API_KEY."
metadata:
  author: Terry Eppler
  version: "1.0.0"
  provider: Congress
---

# us-congress

## Purpose

Retrieve Congress records, bills, laws, and committee reports through the Congress.gov v3 API, with pagination, type filters, and individual record identifiers.

## Tools

- [`normalize_bill_type.py`](scripts/normalize_bill_type.py): Validate a bill type.
- [`normalize_law_type.py`](scripts/normalize_law_type.py): Validate a law type.
- [`normalize_report_type.py`](scripts/normalize_report_type.py): Validate a committee report type.
- [`fetch_congresses.py`](scripts/fetch_congresses.py): Retrieve Congress records.
- [`fetch_bills.py`](scripts/fetch_bills.py): Retrieve bills for a Congress.
- [`fetch_bill.py`](scripts/fetch_bill.py): Retrieve an individual bill.
- [`fetch_laws.py`](scripts/fetch_laws.py): Retrieve laws for a Congress.
- [`fetch_law.py`](scripts/fetch_law.py): Retrieve an individual law.
- [`fetch_reports.py`](scripts/fetch_reports.py): Retrieve committee reports for a Congress.
- [`fetch_report.py`](scripts/fetch_report.py): Retrieve an individual committee report.

## Execution

Run Python from this skill directory. Install dependencies with `python -m pip install -r requirements.txt`.

Set the applicable environment variables before invoking retrieval tools: `CONGRESS_API_KEY`.

Import only the tool required for the task and invoke its function directly. Refer to [REFERENCE.md](references/REFERENCE.md) for arguments and return types.

```python
from scripts.fetch_bill import fetch_bill

result = fetch_bill( congress=119, bill_type='hr', bill_number=1 )
```

## Workflow

Select a tool from the list, review its signature and call it with the required inputs. Processing and analytical tools can operate on existing records without repeating retrieval. Inspect results and handle errors before downstream use.

## Constraints

Respect provider access restrictions, quotas and pagination. Do not expose credentials, raw authenticated URLs or request headers. Use native Python arguments and return values. No CLI, tool registry or Foo installation is required.
