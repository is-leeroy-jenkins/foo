# epa-envirofacts — Tool reference

Retrieve supported EPA table records through path-based Envirofacts queries, apply optional state and facility filters, and package display-oriented records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_table_name.py`

```python
from scripts.validate_table_name import validate_table_name
```

```python
validate_table_name( table_name: str ) -> str:
```

Validate an Envirofacts table name.

Purpose:
   Trim and uppercase the name and require one of the supported tables.

Args:
   table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
       uppercased.

Returns:
   str: Normalized accepted table name.

Raises:
   Exception: Raised when the supplied value fails validation.

### `resolve_table_path.py`

```python
from scripts.resolve_table_path import resolve_table_path
```

```python
resolve_table_path( table_name: str, state_code: str='', facility_name: str='', limit: int=25 ) -> str:
```

Construct an Envirofacts table query path.

Purpose:
   Validate table, state and limit, select STATE or STATE_ABBR according to the table,
   append optional FACILITY_NAME and inclusive zero-based row bounds, and URL-encode each
   segment.

Args:
   table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
       uppercased.
   state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
       to an empty string.
   facility_name (str): Optional facility-name filter. Defaults to an empty string.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.

Returns:
   str: Encoded relative table path ending in JSON.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_rows.py`

```python
from scripts.shape_rows import shape_rows
```

```python
shape_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape provider records for display.

Purpose:
   Skip non-dictionary records and replace underscores in field names with spaces before
   applying title case; preserve associated values unless transformed keys collide.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented row dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped table records.

Purpose:
   Count rows and extract the first row's facility and state using alternative display
   field names.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_facility, and first_state.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_table.py`

```python
from scripts.fetch_table import fetch_table
```

```python
fetch_table( table_name: str, state_code: str='', facility_name: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a supported Envirofacts table.

Purpose:
   Build the encoded table path, retain descriptive filter parameters, retrieve records,
   and shape and summarize the result.

Args:
   table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
       uppercased.
   state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
       to an empty string.
   facility_name (str): Optional facility-name filter. Defaults to an empty string.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, table name, URL, descriptive parameters, summary, shaped rows, and
       raw record list.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
