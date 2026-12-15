# us-congress — Tool reference

Retrieve Congress records, bills, laws, and committee reports through the Congress.gov v3 API, with pagination, type filters, and individual record identifiers.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `CONGRESS_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_bill_type.py`

```python
from scripts.normalize_bill_type import normalize_bill_type
```

```python
normalize_bill_type( bill_type: str ) -> str:
```

Validate a bill type.

Purpose:
   Accept only supported lowercase bill and resolution type codes without changing their
   values.

Args:
   bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.

Returns:
   str: Original accepted bill type.

Raises:
   Exception: Raised when the type is missing or unsupported.

### `normalize_law_type.py`

```python
from scripts.normalize_law_type import normalize_law_type
```

```python
normalize_law_type( law_type: str ) -> str:
```

Validate a law type.

Purpose:
   Accept only pub or priv without changing the supplied value.

Args:
   law_type (str): Law type: pub or priv.

Returns:
   str: Original accepted law type.

Raises:
   Exception: Raised when the type is missing or unsupported.

### `normalize_report_type.py`

```python
from scripts.normalize_report_type import normalize_report_type
```

```python
normalize_report_type( report_type: str ) -> str:
```

Validate a committee report type.

Purpose:
   Accept only hrpt, srpt, or erpt without changing the supplied value.

Args:
   report_type (str): Report type: hrpt, srpt, or erpt.

Returns:
   str: Original accepted report type.

Raises:
   Exception: Raised when the type is missing or unsupported.

### `fetch_congresses.py`

```python
from scripts.fetch_congresses import fetch_congresses
```

```python
fetch_congresses( limit: int=20, offset: int=0, time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve Congress records.

Purpose:
   Build the us-congress endpoint with common list parameters and descending update-date
   sorting.

Args:
   limit (int): Requested record count from 1 through 250. Defaults to 20.
   offset (int): Nonnegative result offset. Defaults to 0.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_bills.py`

```python
from scripts.fetch_bills import fetch_bills
```

```python
fetch_bills( congress: int, bill_type: str='', offset: int=0, limit: int=20, sort: str='updateDate+desc', from_date_time: str='', to_date_time: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve bills for a Congress.

Purpose:
   Build the Congress-specific bill endpoint, optionally restrict bill type, and attach
   paging, sort, and nonblank update-date-time filters.

Args:
   congress (int): Congress number used in the endpoint path.
   bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
       Defaults to an empty string for all types.
   offset (int): Nonnegative result offset. Defaults to 0.
   limit (int): Requested record count from 1 through 250. Defaults to 20.
   sort (str): Nonblank provider sort expression. Defaults to 'updateDate+desc'.
   from_date_time (str): Optional lower update-date-time filter passed to the provider.
       Defaults to an empty string.
   to_date_time (str): Optional upper update-date-time filter passed to the provider.
       Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_bill.py`

```python
from scripts.fetch_bill import fetch_bill
```

```python
fetch_bill( congress: int, bill_type: str, bill_number: int, time: int=20 ) -> ( Dict[ str, Any ] | None):
```

Retrieve an individual bill.

Purpose:
   Validate the bill type and construct the endpoint for the supplied Congress and bill
   number.

Args:
   congress (int): Congress number used in the endpoint path.
   bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
   bill_number (int): Bill or resolution number.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_laws.py`

```python
from scripts.fetch_laws import fetch_laws
```

```python
fetch_laws( congress: int, law_type: str='', offset: int=0, limit: int=20, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve laws for a Congress.

Purpose:
   Build the law collection endpoint, optionally restrict law type, and attach common list
   parameters.

Args:
   congress (int): Congress number used in the endpoint path.
   law_type (str): Law type: pub or priv. Defaults to an empty string for all types.
   offset (int): Nonnegative result offset. Defaults to 0.
   limit (int): Requested record count from 1 through 250. Defaults to 20.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_law.py`

```python
from scripts.fetch_law import fetch_law
```

```python
fetch_law( congress: int, law_type: str, law_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve an individual law.

Purpose:
   Validate the law type and construct the endpoint for the supplied Congress and law
   number.

Args:
   congress (int): Congress number used in the endpoint path.
   law_type (str): Law type: pub or priv.
   law_number (int): Law number.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_reports.py`

```python
from scripts.fetch_reports import fetch_reports
```

```python
fetch_reports( congress: int, report_type: str='', offset: int=0, limit: int=20, conference: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve committee reports for a Congress.

Purpose:
   Build the committee-report collection endpoint, optionally restrict report type, and
   attach paging and conference filters.

Args:
   congress (int): Congress number used in the endpoint path.
   report_type (str): Report type: hrpt, srpt, or erpt. Defaults to an empty string for all
       types.
   offset (int): Nonnegative result offset. Defaults to 0.
   limit (int): Requested record count from 1 through 250. Defaults to 20.
   conference (bool): Conference-report filter. Defaults to False.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_report.py`

```python
from scripts.fetch_report import fetch_report
```

```python
fetch_report( congress: int, report_type: str, report_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve an individual committee report.

Purpose:
   Validate report type and construct the endpoint for the supplied Congress and report
   number.

Args:
   congress (int): Congress number used in the endpoint path.
   report_type (str): Report type: hrpt, srpt, or erpt.
   report_number (int): Committee report number.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
       decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
