# historical-weather — Tool reference

Resolve a named location and retrieve daily and hourly historical weather variables for one calendar date through the Open-Meteo archive endpoint.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `geocode_location.py`

```python
from scripts.geocode_location import geocode_location
```

```python
geocode_location( location: str, count: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_historical.py`

```python
from scripts.fetch_historical import fetch_historical
```

```python
fetch_historical( lat: float, long: float, date: dt.date, zone: str='auto' ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( location: str, date: dt.date, zone: str='auto', count: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
