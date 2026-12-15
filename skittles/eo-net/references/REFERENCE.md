# eo-net — Tool reference

Retrieve NASA EONET v3 event and category records using optional source, category, status, date and bounding-box filters, then shape and summarize records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_bbox.py`

```python
from scripts.validate_bbox import validate_bbox
```

```python
validate_bbox( bbox: str ) -> str:
```

Validate and serialize EONET bounding coordinates.

Purpose:
   Allow empty bounds; otherwise parse four finite values in EONET coordinate order,
   enforce geographic ranges and strict axis ordering, and serialize the numeric values.

Args:
   bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
       longitude within -180 through 180 and latitude within -90 through 90, with strictly
       increasing west-to-east and south-to-north bounds.

Returns:
   str: Comma-separated floating-point bounds in EONET order, or an empty string.

Raises:
   Exception: Raised when bounding coordinates cannot be parsed or violate constraints.

### `validate_date_pair.py`

```python
from scripts.validate_date_pair import validate_date_pair
```

```python
validate_date_pair( start_date: str='', end_date: str='' ) -> Tuple[ str, str ]:
```

Validate optional EONET date bounds.

Purpose:
   Trim both dates, require both or neither, parse nonempty dates using YYYY-MM-DD, and
   reject reversed intervals.

Args:
   start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
       Defaults to an empty string.
   end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
       Defaults to an empty string.

Returns:
   Tuple[str, str]: Trimmed start and end values, both empty when omitted.

Raises:
   Exception: Raised when dates are incomplete, invalid, or reversed.

### `shape_event_rows.py`

```python
from scripts.shape_event_rows import shape_event_rows
```

```python
shape_event_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape EONET natural-event records.

Purpose:
   Extract event metadata and derive status from the closed date. Use the last geometry
   list entry and extract coordinates only for point geometry.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Event IDs, titles, status, closed dates, categories, sources,
       geometry counts and metadata, point coordinates, links, and descriptions.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_category_rows.py`

```python
from scripts.shape_category_rows import shape_category_rows
```

```python
shape_category_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape EONET category records.

Purpose:
   Extract category identifier, title, description, and link.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented category metadata rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped EONET records.

Purpose:
   Count rows, count rows with open status, and retain the first title and categories.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, open_count, first_title, and first_categories.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_events.py`

```python
from scripts.fetch_events import fetch_events
```

```python
fetch_events( source: str='', category: str='', status: str='open', limit: int=25, days: int=30, start_date: str='', end_date: str='', bbox: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve EONET natural events.

Purpose:
   Validate status, integer limit and lookback, optional date pair and bounding box, submit
   event filters including days even when explicit dates are supplied, and package shaped
   events.

Args:
   source (str): Optional event source filter. Defaults to an empty string.
   category (str): Optional event category filter. Defaults to an empty string.
   status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
       'open'.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
       to 30.
   start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
       Defaults to an empty string.
   end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
       Defaults to an empty string.
   bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
       longitude within -180 through 180 and latitude within -90 through 90, with strictly
       increasing west-to-east and south-to-north bounds. Defaults to an empty string.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_categories.py`

```python
from scripts.fetch_categories import fetch_categories
```

```python
fetch_categories( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve EONET event categories.

Purpose:
   Request the categories endpoint without filters and package shaped category metadata.

Args:
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
