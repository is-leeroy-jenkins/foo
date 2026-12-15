# Us Congress — Reference

Retrieve Congress records, bills, laws, and committee reports through the Congress.gov v3 API, with pagination, type filters, and individual record identifiers.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `CONGRESS_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import Congress

provider = Congress( )
result = provider.fetch_bill( congress=119, bill_type='hr', bill_number=1 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
Congress( )
```

## Supported operations

### `fetch_congresses`

```python
fetch_congresses( self, limit: int=20, offset: int=0, time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_bills`

```python
fetch_bills( self, congress: int, bill_type: str='', offset: int=0, limit: int=20, sort: str='updateDate+desc', from_date_time: str='', to_date_time: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_bill`

```python
fetch_bill( self, congress: int, bill_type: str, bill_number: int, time: int=20 ) -> ( Dict[ str, Any ] | None):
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_laws`

```python
fetch_laws( self, congress: int, law_type: str='', offset: int=0, limit: int=20, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_law`

```python
fetch_law( self, congress: int, law_type: str, law_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_reports`

```python
fetch_reports( self, congress: int, report_type: str='', offset: int=0, limit: int=20, conference: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_report`

```python
fetch_report( self, congress: int, report_type: str, report_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
