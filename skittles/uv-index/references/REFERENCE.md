# uv-index — Tool reference

Retrieve EPA UV Index forecasts by ZIP code or city and state using encoded location paths, shape records and summarize the maximum finite UV value.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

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

Summarize UV forecast rows.

Purpose:
   Count rows, retain the first nonempty location and alert, and find the maximum finite
   convertible UV value using supported alternate field names.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, max_uv, first_location, and first_alert.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_daily_zip.py`

```python
from scripts.fetch_daily_zip import fetch_daily_zip
```

```python
fetch_daily_zip( zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve daily UV forecasts by ZIP code.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA daily
   endpoint, and shape and summarize the returned records.

Args:
   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_daily_city_state.py`

```python
from scripts.fetch_daily_city_state import fetch_daily_city_state
```

```python
fetch_daily_city_state( city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve daily UV forecasts by city and state.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA daily
   endpoint, and shape and summarize the returned records.

Args:
   city (str): Nonblank city name without forward or backward path separators.
   state (str): Two-letter alphabetic state code after trimming and uppercasing.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_hourly_zip.py`

```python
from scripts.fetch_hourly_zip import fetch_hourly_zip
```

```python
fetch_hourly_zip( zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve hourly UV forecasts by ZIP code.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA hourly
   endpoint, and shape and summarize the returned records.

Args:
   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_hourly_city_state.py`

```python
from scripts.fetch_hourly_city_state import fetch_hourly_city_state
```

```python
fetch_hourly_city_state( city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve hourly UV forecasts by city and state.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA hourly
   endpoint, and shape and summarize the returned records.

Args:
   city (str): Nonblank city name without forward or backward path separators.
   state (str): Two-letter alphabetic state code after trimming and uppercasing.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
