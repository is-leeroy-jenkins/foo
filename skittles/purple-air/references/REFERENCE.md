# purple-air — Tool reference

Retrieve sensor lists within a geographic bounding box or individual sensor details, validate filters and field selection, and package shaped air-quality records and PM2.5 summaries.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `PURPLEAIR_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_bbox.py`

```python
from scripts.validate_bbox import validate_bbox
```

```python
validate_bbox( nwlng: float, nwlat: float, selng: float, selat: float ) -> Tuple[ float, float, float, float ]:
```

Validate a northwest/southeast bounding box.

Purpose:
   Validate all four coordinates and require west longitude less than east longitude and
   north latitude greater than south latitude.

Args:
   nwlng (float): Finite northwest longitude from -180 through 180 degrees; less than
       selng; booleans are rejected.
   nwlat (float): Finite northwest latitude from -90 through 90 degrees; greater than
       selat; booleans are rejected.
   selng (float): Finite southeast longitude from -180 through 180 degrees; booleans are
       rejected.
   selat (float): Finite southeast latitude from -90 through 90 degrees; booleans are
       rejected.

Returns:
   Tuple[float, float, float, float]: Original accepted northwest longitude, northwest
       latitude, southeast longitude, and southeast latitude.

Raises:
   Exception: Raised when the supplied value fails validation.

### `normalize_fields.py`

```python
from scripts.normalize_fields import normalize_fields
```

```python
normalize_fields( fields: str, default_fields: str ) -> str:
```

Normalize a sensor field selection.

Purpose:
   Use default fields when the requested string is blank, trim comma-separated names,
   discard blank entries, require at least one field, and retain the joined selection.

Args:
   fields (str): Requested comma-separated fields, or blank to use defaults.
   default_fields (str): Nonblank fallback comma-separated fields.

Returns:
   str: Normalized comma-separated field selection.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_sensor_list_rows.py`

```python
from scripts.shape_sensor_list_rows import shape_sensor_list_rows
```

```python
shape_sensor_list_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Shape PurpleAir sensor list records.

Purpose:
   Map each array record to provider field names by position, fill missing cells with None,
   and extract fixed display columns.

Args:
   payload (Dict[str, Any]): Decoded provider response object.

Returns:
   List[Dict[str, Any]]: Sensor index, name, PM2.5, temperature, humidity, coordinates,
       last seen, and location type rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_sensor_detail_rows.py`

```python
from scripts.shape_sensor_detail_rows import shape_sensor_detail_rows
```

```python
shape_sensor_detail_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
```

Shape an individual sensor record.

Purpose:
   Extract the sensor object and fixed detail fields, using the retained sensor index when
   the response omits it.

Args:
   payload (Dict[str, Any]): Decoded provider response object.

Returns:
   List[Dict[str, Any]]: One sensor detail row for a dictionary payload, otherwise an empty
       list.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped sensor records.

Purpose:
   Count rows, retain the first nonempty sensor name or index, and compute maximum finite
   PM2.5 using the list field or CF 1 A detail field.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, max_pm25, and first_name.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_sensors.py`

```python
from scripts.fetch_sensors import fetch_sensors
```

```python
fetch_sensors( nwlng: float, nwlat: float, selng: float, selat: float, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve sensors within a geographic bounding box.

Purpose:
   Validate bounding coordinates and integer filters, normalize requested fields, request
   sensors, and shape the returned array records.

Args:
   nwlng (float): Finite northwest longitude from -180 through 180 degrees; less than
       selng; booleans are rejected.
   nwlat (float): Finite northwest latitude from -90 through 90 degrees; greater than
       selat; booleans are rejected.
   selng (float): Finite southeast longitude from -180 through 180 degrees; booleans are
       rejected.
   selat (float): Finite southeast latitude from -90 through 90 degrees; booleans are
       rejected.
   location_type (int): Integer location type, 0 or 1; booleans are rejected. Defaults to
       0.
   max_age (int): Nonnegative integer age filter passed to PurpleAir. Defaults to 0.
   modified_since (int): Nonnegative integer modification filter passed to PurpleAir.
       Defaults to 0.
   fields (str): Comma-separated field selection; blank uses operation-specific defaults.
       Defaults to an empty string.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_sensor.py`

```python
from scripts.fetch_sensor import fetch_sensor
```

```python
fetch_sensor( sensor_index: int, fields: str='', time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve an individual PurpleAir sensor.

Purpose:
   Validate sensor index, normalize fields, request its endpoint, and shape detail
   metadata.

Args:
   sensor_index (int): Positive integer sensor index; booleans are rejected.
   fields (str): Comma-separated field selection; blank uses operation-specific defaults.
       Defaults to an empty string.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
