# usgs-water-data — Tool reference

Retrieve monitoring locations, time-series metadata, and latest continuous or daily observations through collection items endpoints, shape records, and package summaries and raw responses.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `USGS_WATERDATA_API_KEY`, `USGS_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_collection.py`

```python
from scripts.validate_collection import validate_collection
```

```python
validate_collection( collection: str ) -> str:
```

Validate an OGC collection identifier.

Purpose:
   Accept only the four supported monitoring and observation collection identifiers.

Args:
   collection (str): monitoring-locations, time-series-metadata, latest-continuous, or
       latest-daily.

Returns:
   str: Original accepted collection identifier.

Raises:
   Exception: Raised when the supplied value is missing, invalid, or outside the accepted
       constraints.

### `validate_parameter_code.py`

```python
from scripts.validate_parameter_code import validate_parameter_code
```

```python
validate_parameter_code( parameter_code: str ) -> str:
```

Validate an optional parameter code.

Purpose:
   Accept a blank value or a truthy string matching exactly five digits; return the
   original value.

Args:
   parameter_code (str): Optional five-digit USGS parameter code.

Returns:
   str: Original accepted parameter code.

Raises:
   Exception: Raised when a nonblank code does not match the required format.

### `coalesce_records.py`

```python
from scripts.coalesce_records import coalesce_records
```

```python
coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Extract dictionary records from a response.

Purpose:
   Filter list payloads to dictionaries, select the first list under supported collection
   keys in dictionary payloads, or wrap a standalone dictionary; return an empty list for
   other payloads.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Extracted dictionary records.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_monitoring_locations.py`

```python
from scripts.shape_monitoring_locations import shape_monitoring_locations
```

```python
shape_monitoring_locations( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape monitoring location records.

Purpose:
   Read nested properties or the record itself, prefer geometry coordinates, and fall back
   to alternate provider property names for location metadata.

Args:
   records (List[Dict[str, Any]]): Provider records, optionally containing nested
       properties and geometry.

Returns:
   List[Dict[str, Any]]: Location ID, name, site type, state and county codes, latitude,
       and longitude rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_time_series_metadata.py`

```python
from scripts.shape_time_series_metadata import shape_time_series_metadata
```

```python
shape_time_series_metadata( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape time-series metadata records.

Purpose:
   Extract location, parameter, statistic, unit, and time bounds using alternate provider
   field names.

Args:
   records (List[Dict[str, Any]]): Provider records, optionally containing nested
       properties and geometry.

Returns:
   List[Dict[str, Any]]: Location identifiers and names, parameter codes and names,
       statistic IDs, units, and begin/end times.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_latest_values.py`

```python
from scripts.shape_latest_values import shape_latest_values
```

```python
shape_latest_values( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape latest observation records.

Purpose:
   Extract location, parameter, statistic, measured value, unit, time, and approval status
   using alternate provider field names and truthiness-based fallbacks.

Args:
   records (List[Dict[str, Any]]): Provider records, optionally containing nested
       properties and geometry.

Returns:
   List[Dict[str, Any]]: Display-oriented latest observation rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped water data rows.

Purpose:
   Count records and retain the first row's location, parameter, value, and time as
   strings, using empty strings when missing or falsey.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_location, first_parameter, first_value, and first_time.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_monitoring_locations.py`

```python
from scripts.fetch_monitoring_locations import fetch_monitoring_locations
```

```python
fetch_monitoring_locations( monitoring_location_id: str='', state_code: str='', county_code: str='', site_type: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve monitoring locations.

Purpose:
   Request the monitoring-locations collection using optional geographic and site filters,
   extract records, and shape location metadata.

Args:
   monitoring_location_id (str): Optional monitoring location identifier. Defaults to an
       empty string.
   state_code (str): Optional state code. Defaults to an empty string.
   county_code (str): Optional county code. Defaults to an empty string.
   site_type (str): Optional site type. Defaults to an empty string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_time_series_metadata.py`

```python
from scripts.fetch_time_series_metadata import fetch_time_series_metadata
```

```python
fetch_time_series_metadata( monitoring_location_id: str='', parameter_code: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve time-series metadata.

Purpose:
   Request the time-series-metadata collection using a required monitoring location
   identifier, optional parameter code and validated limit, then shape time-series metadata
   records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_latest_continuous.py`

```python
from scripts.fetch_latest_continuous import fetch_latest_continuous
```

```python
fetch_latest_continuous( monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest continuous observations.

Purpose:
   Request the latest-continuous collection using a required monitoring location
   identifier, optional parameter code and validated limit, then shape latest observation
   records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_latest_daily.py`

```python
from scripts.fetch_latest_daily import fetch_latest_daily
```

```python
fetch_latest_daily( monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest daily observations.

Purpose:
   Request the latest-daily collection using a required monitoring location identifier,
   optional parameter code and validated limit, then shape latest observation records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
