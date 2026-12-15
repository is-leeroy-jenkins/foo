# nasa-firms — Tool reference

Retrieve CSV area detections and sensor data-availability records through NASA FIRMS, validate source and geographic filters, shape records, and redact the map-key path segment in returned URLs.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `FIRMS_MAP_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_source.py`

```python
from scripts.validate_source import validate_source
```

```python
validate_source( source: str ) -> str:
```

Validate a FIRMS product source.

Purpose:
   Trim and uppercase the supplied source and accept only the supported LANDSAT, MODIS and
   VIIRS identifiers.

Args:
   source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
       VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.

Returns:
   str: Normalized accepted source.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_sensor.py`

```python
from scripts.validate_sensor import validate_sensor
```

```python
validate_sensor( sensor: str ) -> str:
```

Validate a FIRMS sensor selector.

Purpose:
   Trim and uppercase the supplied sensor and accept only supported sensor identifiers.

Args:
   sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
       and uppercased.

Returns:
   str: Normalized accepted sensor.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_area_coordinates.py`

```python
from scripts.validate_area_coordinates import validate_area_coordinates
```

```python
validate_area_coordinates( area_coordinates: str='world' ) -> str:
```

Validate the FIRMS geographic selector.

Purpose:
   Normalize world to lowercase or parse four finite geographic coordinates, require strict
   west-to-east and south-to-north ordering, and serialize using general numeric format.

Args:
   area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
       bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
       with strictly increasing axes. Defaults to 'world'.

Returns:
   str: World selector or comma-separated numeric bounds.

Raises:
   Exception: Raised when the supplied value fails validation.

### `csv_to_rows.py`

```python
from scripts.csv_to_rows import csv_to_rows
```

```python
csv_to_rows( csv_text: str ) -> List[ Dict[ str, Any ] ]:
```

Parse FIRMS CSV records.

Purpose:
   Return no rows for blank text; require at least two nonblank header fields and reject
   records containing extra cells. Convert field names to title case with spaces, retaining
   CSV string values and None for missing cells.

Args:
   csv_text (str): Raw CSV response text.

Returns:
   List[Dict[str, Any]]: Display-oriented CSV record dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped FIRMS records.

Purpose:
   Count rows and extract date, sensor, latitude and longitude from the first row using
   alternative display field names and truthiness-based fallbacks.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_date, first_sensor, first_lat, and first_lon.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_area.py`

```python
from scripts.fetch_area import fetch_area
```

```python
fetch_area( source: str, area_coordinates: str='world', day_range: int=1, date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve FIRMS area fire-detection records.

Purpose:
   Validate source, geographic selector, integer day range and optional date; construct the
   authenticated area CSV path, retrieve and parse records, and package the response.

Args:
   source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
       VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.
   area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
       bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
       with strictly increasing axes. Defaults to 'world'.
   day_range (int): Integer from 1 through 5; booleans are rejected. Defaults to 1.
   date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
       string.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
       summary, shaped rows, and raw CSV text.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_data_availability.py`

```python
from scripts.fetch_data_availability import fetch_data_availability
```

```python
fetch_data_availability( sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve FIRMS sensor data availability.

Purpose:
   Validate sensor, construct the authenticated data_availability CSV path, retrieve and
   parse records, and package the result.

Args:
   sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
       and uppercased. Defaults to 'ALL'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
       summary, shaped rows, and raw CSV text.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
