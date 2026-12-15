# air-now — Tool reference

Retrieve current air-quality observations or forecasts by ZIP code or geographic coordinates, shape AQI records, and summarize maximum AQI while excluding the API key from returned parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `AIRNOW_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `shape_rows.py`

```python
from scripts.shape_rows import shape_rows
```

```python
shape_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape AirNow observation or forecast records.

Purpose:
   Extract observed date and hour, reporting area, state, coordinates, pollutant, AQI,
   category name, action day, and discussion.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented air-quality rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize air-quality rows.

Purpose:
   Count rows, retain the first nonempty reporting area, and find the maximum convertible
   AQI with its associated pollutant and category.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, max_aqi, dominant_parameter, top_category, and reporting_area.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_current_zip.py`

```python
from scripts.fetch_current_zip import fetch_current_zip
```

```python
fetch_current_zip( zip_code: str, distance: int=25, time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve current observations by ZIP code.

Purpose:
   Trim and validate the ZIP code, validate positive integer distance, request current
   observations, and package the records.

Args:
   zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
   distance (int): Positive integer search distance passed to AirNow; booleans are
       rejected. Defaults to 25.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
       rows, and raw record list.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_current_latlon.py`

```python
from scripts.fetch_current_latlon import fetch_current_latlon
```

```python
fetch_current_latlon( latitude: float, longitude: float, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve current observations by coordinates.

Purpose:
   Validate finite geographic coordinates and positive integer distance, request current
   observations, and package the records.

Args:
   latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
   longitude (float): Finite longitude from -180 through 180 degrees; booleans are
       rejected.
   distance (int): Positive integer search distance passed to AirNow; booleans are
       rejected. Defaults to 25.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
       rows, and raw record list.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_forecast_zip.py`

```python
from scripts.fetch_forecast_zip import fetch_forecast_zip
```

```python
fetch_forecast_zip( zip_code: str, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve forecasts by ZIP code.

Purpose:
   Validate ZIP code and positive integer distance, trim the required forecast date,
   request forecasts, and package the records.

Args:
   zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
   date (str): Nonblank forecast date string, trimmed before submission; no calendar
       parsing is performed.
   distance (int): Positive integer search distance passed to AirNow; booleans are
       rejected. Defaults to 25.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
       rows, and raw record list.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_forecast_latlon.py`

```python
from scripts.fetch_forecast_latlon import fetch_forecast_latlon
```

```python
fetch_forecast_latlon( latitude: float, longitude: float, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve forecasts by coordinates.

Purpose:
   Validate geographic coordinates and positive integer distance, trim the required
   forecast date, request forecasts, and package the records.

Args:
   latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
   longitude (float): Finite longitude from -180 through 180 degrees; booleans are
       rejected.
   date (str): Nonblank forecast date string, trimmed before submission; no calendar
       parsing is performed.
   distance (int): Positive integer search distance passed to AirNow; booleans are
       rejected. Defaults to 25.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
       rows, and raw record list.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
