# naval-observatory — Tool reference

Validate the observation date, time, and geographic coordinates, retrieve celestial-navigation data, and package the provider response with the submitted parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_date.py`

```python
from scripts.validate_date import validate_date
```

```python
validate_date( date_value: str ) -> str:
```

Validate an observation date.

Purpose:
   Parse the supplied date and enforce the supported year range of 1800 through 2050.

Args:
   date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.

Returns:
   str: Original date string after validation.

Raises:
   Exception: Raised when the date is missing, invalid, or outside the supported year range.

### `validate_time.py`

```python
from scripts.validate_time import validate_time
```

```python
validate_time( time_value: str ) -> str:
```

Validate an observation time.

Purpose:
   Match a 24-hour time with optional seconds and one to six fractional second digits.

Args:
   time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
       to six fractional second digits.

Returns:
   str: Original time string after validation.

Raises:
   Exception: Raised when the time is missing or does not match the accepted format.

### `validate_coordinates.py`

```python
from scripts.validate_coordinates import validate_coordinates
```

```python
validate_coordinates( latitude: float, longitude: float ) -> tuple[ float, float ]:
```

Validate geographic coordinates.

Purpose:
   Check that latitude and longitude are finite and within their respective geographic
   bounds.

Args:
   latitude (float): Finite latitude in decimal degrees, from -90 through 90.
   longitude (float): Finite longitude in decimal degrees, from -180 through 180.

Returns:
   tuple[float, float]: Original latitude and longitude values in that order.

Raises:
   Exception: Raised when either coordinate is missing, nonfinite, or outside its geographic
       bounds.

### `fetch_celnav.py`

```python
from scripts.fetch_celnav import fetch_celnav
```

```python
fetch_celnav( date_value: str, time_value: str, latitude: float, longitude: float, location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve celestial-navigation data.

Purpose:
   Validate observation inputs, send the date, time, and coordinate pair to the USNO celnav
   endpoint, check HTTP status and provider errors, and package the JSON object.

Args:
   date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.
   time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
       to six fractional second digits.
   latitude (float): Finite latitude in decimal degrees, from -90 through 90.
   longitude (float): Finite longitude in decimal degrees, from -180 through 180.
   location_label (str): Optional descriptive location label retained in the result. Defaults
       to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, location label, and decoded
       celestial-navigation data.

Raises:
   Exception: Raised when input validation, provider retrieval, or response processing fails.
