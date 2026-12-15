# Historical Weather — Reference

Resolve a named location and retrieve daily and hourly historical weather variables for one calendar date through the Open-Meteo archive endpoint.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from datetime import date
from scripts.fetchers import HistoricalWeather

provider = HistoricalWeather( )
result = provider.fetch( location='Washington, DC', date=date.fromisoformat( '2025-01-01' ) )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
HistoricalWeather( )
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

### `fetch_historical`

```python
fetch_historical( self, lat: float, long: float, date: dt.date, zone: str='auto' ) -> Dict[ str, Any ] | None:
```

Retrieve historical weather for one date.

Purpose:
   Validate geographic bounds and the datetime.date input, use its ISO representation as
   both archive start and end date, and request daily and hourly metrics with a fixed
   thirty-second timeout.

Args:
   lat (float): Finite latitude in decimal degrees, from -90 through 90.
   long (float): Finite longitude in decimal degrees, from -180 through 180.
   date (dt.date): Target calendar date.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.

Returns:
   Dict[str, Any]: Location, coordinates, timezone, target date, endpoint URL, submitted
       parameters, and decoded archive data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch`

```python
fetch( self, location: str, date: dt.date, zone: str='auto', count: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve historical weather for a named location.

Purpose:
   Resolve the location, return a diagnostic dictionary if no usable coordinates are
   available, otherwise retrieve the requested date and attach geocoding metadata.

Args:
   location (str): Nonblank location name to search.
   date (dt.date): Target calendar date.
   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
   count (int): Positive number of geocoding candidates requested. Defaults to 10.

Returns:
   Dict[str, Any]: Historical response with geocoding metadata, or a diagnostic message and
       empty data when coordinates cannot be resolved.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
