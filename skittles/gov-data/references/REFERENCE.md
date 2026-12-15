# gov-data — Tool reference

Search GovInfo publications, retrieve package summaries, and list collection packages using the configured API key and provider pagination controls.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOVINFO_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_sort_field.py`

```python
from scripts.validate_sort_field import validate_sort_field
```

```python
validate_sort_field( sort_field: str ) -> str:
```

Validate a GovInfo search sort field.

Purpose:
   Accept only score or lastModified.

Args:
   sort_field (str): score or lastModified.

Returns:
   str: Original accepted sort field.

Raises:
   Exception: Raised when the field is missing or unsupported.

### `validate_sort_order.py`

```python
from scripts.validate_sort_order import validate_sort_order
```

```python
validate_sort_order( sort_order: str ) -> str:
```

Validate a GovInfo search sort direction.

Purpose:
   Accept only ASC or DESC.

Args:
   sort_order (str): ASC or DESC.

Returns:
   str: Original accepted sort direction.

Raises:
   Exception: Raised when the direction is missing or unsupported.

### `fetch_search.py`

```python
from scripts.fetch_search import fetch_search
```

```python
fetch_search( query: str, page_size: int=10, offset_mark: str='*', sort_field: str = 'score', sort_order: str='DESC', time: int=20 ) -> Dict[ str, Any ] | None:
```

Search GovInfo publications.

Purpose:
   Validate query, paging and sorting options, submit a JSON POST to the search endpoint,
   and package the decoded response.

Args:
   query (str): Nonblank GovInfo search expression.
   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
   sort_field (str): score or lastModified. Defaults to 'score'.
   sort_order (str): ASC or DESC. Defaults to 'DESC'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_package_summary.py`

```python
from scripts.fetch_package_summary import fetch_package_summary
```

```python
fetch_package_summary( package_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a GovInfo package summary.

Purpose:
   Request the package summary endpoint by package identifier and package its decoded
   response.

Args:
   package_id (str): Nonblank GovInfo package identifier.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_collection.py`

```python
from scripts.fetch_collection import fetch_collection
```

```python
fetch_collection( collection: str, start_date: str, page_size: int=10, offset_mark: str='*', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve GovInfo collection packages.

Purpose:
   Build the collection endpoint using the collection code and start-date path value,
   attach pagination parameters, and package the decoded response.

Args:
   collection (str): Nonblank collection code.
   start_date (str): Nonblank start-date path value passed to GovInfo.
   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
