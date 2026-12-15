# tides-and-currents — Tool reference

Retrieve station metadata, water-level observations, or tide predictions using NOAA metadata and data endpoints, validated station and date arguments, and selectable datum, units and time zone.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_station_id.py`

```python
from scripts.validate_station_id import validate_station_id
```

```python
validate_station_id( station_id: str ) -> str:
```

Validate a NOAA station identifier.

Purpose:
   Trim the identifier and require the permitted characters and length.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.

Returns:
   str: Trimmed station identifier.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_date_range.py`

```python
from scripts.validate_date_range import validate_date_range
```

```python
validate_date_range( begin_date: str, end_date: str ) -> Tuple[ str, str ]:
```

Validate a NOAA calendar date interval.

Purpose:
   Require eight digits for each date, parse valid calendar dates, and reject reversed
   intervals.

Args:
   begin_date (str): Valid calendar date in YYYYMMDD format.
   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.

Returns:
   Tuple[str, str]: Trimmed begin and end date strings.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_datum.py`

```python
from scripts.validate_datum import validate_datum
```

```python
validate_datum( datum: str ) -> str:
```

Validate the vertical datum.

Purpose:
   Trim and uppercase the datum and accept only the listed codes.

Args:
   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.

Returns:
   str: Normalized accepted datum.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_interval.py`

```python
from scripts.validate_interval import validate_interval
```

```python
validate_interval( interval: str ) -> str:
```

Validate the prediction interval.

Purpose:
   Trim and lowercase the interval and accept only the supported codes.

Args:
   interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased.

Returns:
   str: Normalized accepted interval.

Raises:
   Exception: Raised when the supplied value fails validation.

### `shape_station_rows.py`

```python
from scripts.shape_station_rows import shape_station_rows
```

```python
shape_station_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Shape NOAA station metadata.

Purpose:
   Use the first stations list entry, a stations dictionary, or the top-level payload;
   construct one display-oriented station row even when metadata is empty.

Args:
   payload (Dict[str, Any]): Decoded provider response object.

Returns:
   List[Dict[str, Any]]: One row containing station ID, name, state, coordinates, timezone,
       Great Lakes flag, SHEF code, and details link.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_data_rows.py`

```python
from scripts.shape_data_rows import shape_data_rows
```

```python
shape_data_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Shape observations or predictions.

Purpose:
   Read data or, when data is None, predictions; skip non-dictionaries and convert field
   names to title case with spaces.

Args:
   payload (Dict[str, Any]): Decoded provider response object.

Returns:
   List[Dict[str, Any]]: Display-oriented observation or prediction rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped NOAA records.

Purpose:
   Count rows and extract first-row station, value and time with truthiness-based
   alternative-field selection.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_station, first_value, and first_time.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_station.py`

```python
from scripts.fetch_station import fetch_station
```

```python
fetch_station( station_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve NOAA station metadata.

Purpose:
   Validate station ID, request its metadata JSON endpoint, shape one station row, and
   package the response.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_water_level.py`

```python
from scripts.fetch_water_level import fetch_water_level
```

```python
fetch_water_level( station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve water-level observations.

Purpose:
   Validate station, dates, datum, units and timezone; request the water_level product and
   shape the returned observation records.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   begin_date (str): Valid calendar date in YYYYMMDD format.
   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
       Defaults to 'MLLW'.
   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_tide_predictions.py`

```python
from scripts.fetch_tide_predictions import fetch_tide_predictions
```

```python
fetch_tide_predictions( station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve tide predictions.

Purpose:
   Validate station, dates, datum, units, timezone and interval; request the predictions
   product and shape the returned records.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   begin_date (str): Valid calendar date in YYYYMMDD format.
   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
       Defaults to 'MLLW'.
   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
   interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to
       'hilo'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
