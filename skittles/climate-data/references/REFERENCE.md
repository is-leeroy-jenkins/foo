# climate-data — Tool reference

Search NCEI datasets and retrieve climate data through separate search and data endpoints, validate time intervals and pagination, and shape decoded records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_date_range.py`

```python
from scripts.validate_date_range import validate_date_range
```

```python
validate_date_range( start_date: str, end_date: str ) -> Tuple[ str, str ]:
```

Validate a climate observation date range.

Purpose:
   Trim both values, parse ISO 8601 dates or datetimes with Z/z interpreted as UTC, reject
   mixed timezone-aware and naive values, and require a nondecreasing interval.

Args:
   start_date (str): ISO 8601 start date or datetime.
   end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
       supplied; both must consistently include or omit timezone information.

Returns:
   Tuple[str, str]: Trimmed original start and end date strings.

Raises:
   Exception: Raised when dates are missing, invalid, incompatible, or reversed.

### `coalesce_records.py`

```python
from scripts.coalesce_records import coalesce_records
```

```python
coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Extract dictionary records from a response.

Purpose:
   Filter list payloads to dictionaries, select the first list under results, data, items,
   or records in a dictionary payload, or wrap a standalone dictionary. Return an empty
   list for other payloads.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Extracted dictionary records.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_dataset_rows.py`

```python
from scripts.shape_dataset_rows import shape_dataset_rows
```

```python
shape_dataset_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape climate dataset metadata.

Purpose:
   Extract identifier, dataset, title, description, and date bounds using alternate
   provider field names.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented climate dataset rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_data_rows.py`

```python
from scripts.shape_data_rows import shape_data_rows
```

```python
shape_data_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape climate data records.

Purpose:
   Replace underscores in each field name with spaces, apply title case, and preserve the
   associated values.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Climate data dictionaries with display-oriented field names.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped climate records.

Purpose:
   Count rows and derive the first title and dataset from the first row's available
   metadata fields.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_title, and first_dataset.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_datasets.py`

```python
from scripts.fetch_datasets import fetch_datasets
```

```python
fetch_datasets( keyword: str='', start_date: str='', end_date: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_data.py`

```python
from scripts.fetch_data import fetch_data
```

```python
fetch_data( dataset: str, start_date: str, end_date: str, stations: str='', data_types: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.
