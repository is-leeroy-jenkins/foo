# earth-observatory — Tool reference

Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA EONET v3 API, packaging the selected collection with request metadata.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch_events.py`

```python
from scripts.fetch_events import fetch_events
```

```python
fetch_events( status: str='open', category: str='', source: str='', limit: int=20, days: int=30, start_date: str='', end_date: str='', time: int=20 ) -> Dict[ str, Any ]:
```

Retrieve natural events.

Purpose:
   Validate status, positive limits and paired dates; request events using an explicit date
   range when present, otherwise use the lookback period.

Args:
   status (str): Event status: open, closed, or all. Defaults to 'open'.
   category (str): Optional category filter. Defaults to an empty string.
   source (str): Optional source filter. Defaults to an empty string.
   limit (int): Positive requested event count. Defaults to 20.
   days (int): Positive lookback in days when no explicit dates are supplied. Defaults to
       30.
   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
       empty string.
   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
       empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, events collection, title, and description.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_categories.py`

```python
from scripts.fetch_categories import fetch_categories
```

```python
fetch_categories( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve event categories.

Purpose:
   Request the categories endpoint and validate that the returned category collection is a
   list.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, categories collection, title, and description.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_sources.py`

```python
from scripts.fetch_sources import fetch_sources
```

```python
fetch_sources( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve event sources.

Purpose:
   Request the sources endpoint and validate that the returned source collection is a list.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, sources collection, title, and description.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_layers.py`

```python
from scripts.fetch_layers import fetch_layers
```

```python
fetch_layers( category: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve imagery-layer metadata.

Purpose:
   Optionally validate a category identifier, request the layers endpoint, and flatten
   nested category layer lists or use the top-level layers list.

Args:
   category (str): Optional category identifier containing letters, digits, underscores, or
       hyphens. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, category, flattened layer list, title, and
       description.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.
