# Air Now — Reference

Retrieve current air-quality observations or forecasts by ZIP code or geographic coordinates, shape AQI records, and summarize maximum AQI while excluding the API key from returned parameters.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `AIRNOW_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import AirNow

provider = AirNow( )
result = provider.fetch_current_zip( zip_code='20001' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
AirNow( )
```

## Supported operations

### `fetch_current_zip`

```python
fetch_current_zip( self, zip_code: str, distance: int=25, time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_current_latlon`

```python
fetch_current_latlon( self, latitude: float, longitude: float, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_forecast_zip`

```python
fetch_forecast_zip( self, zip_code: str, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_forecast_latlon`

```python
fetch_forecast_latlon( self, latitude: float, longitude: float, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
