# us-census — Tool reference

Retrieve dataset variable metadata and geographic data tables, applying variable selection and optional predicates and converting tabular JSON to column names and row dictionaries.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `CENSUS_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_fields.py`

```python
from scripts.normalize_fields import normalize_fields
```

```python
normalize_fields( fields: str ) -> str:
```

Parse Census variable selection.

Purpose:
   Split comma-separated names, trim and discard blank entries, retain the resulting list,
   and reject an empty selection.

Args:
   fields (str): Nonblank comma-separated Census variable names.

Returns:
   str: Comma-separated nonblank variable names.

Raises:
   Exception: Raised when field selection is missing or cannot produce any variables.

### `parse_predicates.py`

```python
from scripts.parse_predicates import parse_predicates
```

```python
parse_predicates( predicates: str='' ) -> Dict[ str, Any ]:
```

Parse additional Census predicates.

Purpose:
   Reset the predicate dictionary, parse nonblank lines on the first equals sign, trim
   names and values, and reject missing separators or blank keys and values.

Args:
   predicates (str): Optional newline-separated key=value filters. Defaults to an empty
       string.

Returns:
   Dict[str, Any]: Parsed predicate names mapped to string values; duplicate names retain
       the last value.

Raises:
   Exception: Raised when a predicate line is malformed.

### `shape_table.py`

```python
from scripts.shape_table import shape_table
```

```python
shape_table( rows: List[ Any ] ) -> Dict[ str, Any ]:
```

Convert Census table rows to records.

Purpose:
   Use the first list row as column names, convert subsequent list rows to dictionaries,
   fill missing cells with empty strings, and ignore extra cells and non-list data rows.

Args:
   rows (List[Any]): Census tabular response containing a header row followed by records.

Returns:
   Dict[str, Any]: Column names, row dictionaries, and record count; empty collections for
       empty input.

Raises:
   Exception: Raised when table shaping fails.

### `fetch_variables.py`

```python
from scripts.fetch_variables import fetch_variables
```

```python
fetch_variables( year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve Census variable metadata.

Purpose:
   Validate vintage and dataset path, request variables.json without an API key, and reject
   non-object or error-bearing JSON.

Args:
   year (str): Four-digit Census dataset vintage.
   dataset (str): Dataset path containing slash-separated segments of letters, digits,
       underscores, or hyphens.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters excluding the key, and decoded variable metadata.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_data.py`

```python
from scripts.fetch_data import fetch_data
```

```python
fetch_data( year: str, dataset: str, fields: str, geography_for: str='', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve Census geographic data.

Purpose:
   Validate dataset identifiers, parse predicates and variables, require target geography,
   and attach optional parent geography and configured API key. Require a JSON table with a
   list header row and shape its records.

Args:
   year (str): Four-digit Census dataset vintage.
   dataset (str): Dataset path containing slash-separated segments of letters, digits,
       underscores, or hyphens.
   fields (str): Nonblank comma-separated Census variable names.
   geography_for (str): Required Census geography selector for the 'for' parameter.
   geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
       to an empty string.
   predicates (str): Optional newline-separated key=value filters. Defaults to an empty
       string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters excluding the key, shaped columns and records, and
       raw tabular response.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
