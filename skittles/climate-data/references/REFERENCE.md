# Climate Data — Reference

Search NCEI datasets and retrieve climate data through separate search and data endpoints, validate time intervals and pagination, and shape decoded records.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import ClimateData

provider = ClimateData( )
result = provider.fetch_datasets( keyword='temperature' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
ClimateData( )
```

## Supported operations

### `fetch_datasets`

```python
fetch_datasets( self, keyword: str='', start_date: str='', end_date: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
```

Search NCEI climate datasets.

Purpose:
   Validate integer paging and optional ISO date filters, query the datasets search path
   with keyword and date parameters, and package shaped metadata.

Args:
   keyword (str): Optional dataset-search keyword. Defaults to an empty string.
   start_date (str): ISO 8601 start date or datetime. Defaults to an empty string.
   end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
       supplied; both must consistently include or omit timezone information. Defaults to
       an empty string.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   offset (int): Integer offset from 0 through 10000; booleans are rejected. Defaults to 0.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_data`

```python
fetch_data( self, dataset: str, start_date: str, end_date: str, stations: str='', data_types: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve NCEI climate observations.

Purpose:
   Validate dataset and required date range, attach optional station and data-type
   selectors and limit, request JSON, and package shaped data.

Args:
   dataset (str): Nonblank dataset identifier.
   start_date (str): ISO 8601 start date or datetime.
   end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
       supplied; both must consistently include or omit timezone information.
   stations (str): Optional provider station selection. Defaults to an empty string.
   data_types (str): Optional provider data-type selection. Defaults to an empty string.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
