# usgs-science-base — Tool reference

Search ScienceBase items or retrieve a single item, validate catalog paths and pagination, and package shaped metadata and raw records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `coalesce_records.py`

```python
from scripts.coalesce_records import coalesce_records
```

```python
coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Extract dictionary records from a response.

Purpose:
   Filter list payloads to dictionaries, select the first list under items, results, or
   data in a dictionary payload, or wrap a standalone dictionary. Return an empty list for
   other payloads.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Extracted dictionary records.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_single_item.py`

```python
from scripts.shape_single_item import shape_single_item
```

```python
shape_single_item( item: Dict[ str, Any ] ) -> Dict[ str, Any ]:
```

Shape a ScienceBase item.

Purpose:
   Extract item metadata, flag non-None spatial metadata, count file, web-link and contact
   lists, and retain the raw item. Non-dictionary input is replaced with an empty
   dictionary.

Args:
   item (Dict[str, Any]): Decoded ScienceBase item dictionary.

Returns:
   Dict[str, Any]: Item ID, title, type, updated date, summary, spatial flag, counts, and
       raw item.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_item_rows.py`

```python
from scripts.shape_item_rows import shape_item_rows
```

```python
shape_item_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape ScienceBase item records.

Purpose:
   Apply single-item shaping to each supplied record.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Shaped ScienceBase item rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped ScienceBase records.

Purpose:
   Count rows and rows with spatial metadata, and retain the first title and type.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_title, first_type, and spatial_count.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_items.py`

```python
from scripts.fetch_items import fetch_items
```

```python
fetch_items( q: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Search ScienceBase catalog items.

Purpose:
   Validate pagination, request JSON with optional query and fields, extract records, and
   package shaped item rows.

Args:
   q (str): Optional search expression. Defaults to an empty string.
   max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
       Defaults to 25.
   offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
       0.
   fields (str): Optional provider field-selection expression. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_item.py`

```python
from scripts.fetch_item import fetch_item
```

```python
fetch_item( item_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a single ScienceBase catalog item.

Purpose:
   Require an item identifier, request its catalog path, shape the decoded item, and
   package one row.

Args:
   item_id (str): Nonblank ScienceBase item identifier.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
