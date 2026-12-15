# Open Weather — Reference

Resolve locations through Open-Meteo geocoding and retrieve current, hourly, or daily weather variables using configured measurement units.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import OpenWeather

provider = OpenWeather( )
result = provider.fetch( location='Washington, DC' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
OpenWeather( )
```

## Supported operations

### `geocode_location`

```python
geocode_location( self, location: str, count: int=10 ) -> Dict[ str, Any ] | None:
```

Resolve a location using Open-Meteo geocoding.

Purpose:
   Request location candidates with a fixed twenty-second timeout, validate the response
   object and results list, retain coordinates and available timezone from the first
   candidate.

Args:
   location (str): Nonblank location name to search.
   count (int): Positive number of geocoding candidates requested. Defaults to 10.

Returns:
   Dict[str, Any] | None: First geocoding record, or None when no candidates are returned.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_current`

```python
fetch_current( self, lat: float, long: float, zone: str='auto', past_days: int=0 ) -> Dict[ str, Any ] | None:
```

Retrieve current weather by coordinates.

Purpose:
   Validate coordinates and timezone, submit current variables and preceding-day setting to
   the forecast endpoint using a fixed thirty-second timeout, and package the response.

Args:
   lat (float): Finite latitude in decimal degrees, from -90 through 90.
   long (float): Finite longitude in decimal degrees, from -180 through 180.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
   past_days (int): Requested number of preceding days. Defaults to 0.

Returns:
   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
       parameters, and decoded weather data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_hourly`

```python
fetch_hourly( self, lat: float, long: float, zone: str='auto', forecast_days: int=7, past_days: int=0 ) -> Dict[ str, Any ] | None:
```

Retrieve hourly weather by coordinates.

Purpose:
   Validate coordinates and timezone, submit configured hourly variables and requested
   forecast and preceding days using a fixed thirty-second timeout.

Args:
   lat (float): Finite latitude in decimal degrees, from -90 through 90.
   long (float): Finite longitude in decimal degrees, from -180 through 180.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
   forecast_days (int): Requested number of forecast days. Defaults to 7.
   past_days (int): Requested number of preceding days. Defaults to 0.

Returns:
   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
       parameters, and decoded weather data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_daily`

```python
fetch_daily( self, lat: float, long: float, zone: str='auto', forecast_days: int=7, past_days: int=0 ) -> Dict[ str, Any ] | None:
```

Retrieve daily weather by coordinates.

Purpose:
   Validate coordinates and timezone, submit configured daily variables and requested
   forecast and preceding days using a fixed thirty-second timeout.

Args:
   lat (float): Finite latitude in decimal degrees, from -90 through 90.
   long (float): Finite longitude in decimal degrees, from -180 through 180.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
   forecast_days (int): Requested number of forecast days. Defaults to 7.
   past_days (int): Requested number of preceding days. Defaults to 0.

Returns:
   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
       parameters, and decoded weather data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch`

```python
fetch( self, location: str, mode: str='current', zone: str='auto', forecast_days: int=7, past_days: int=0, count: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve weather for a named location.

Purpose:
   Geocode the location, return a diagnostic dictionary if no usable coordinates are
   available, otherwise dispatch the selected weather mode and attach geocoding metadata.

Args:
   location (str): Nonblank location name to search.
   mode (str): current, hourly, or daily. Defaults to 'current'.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
   forecast_days (int): Requested number of forecast days. Defaults to 7.
   past_days (int): Requested number of preceding days. Defaults to 0.
   count (int): Positive number of geocoding candidates requested. Defaults to 10.

Returns:
   Dict[str, Any]: Packaged weather response with geocoding metadata, or a diagnostic
       message and empty data when geocoding fails to resolve coordinates.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
