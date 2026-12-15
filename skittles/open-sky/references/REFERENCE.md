# open-sky — Tool reference

Retrieve aircraft state vectors, historical aircraft flights, airport arrivals and departures, and aircraft tracks through OpenSky API endpoints, using OAuth2 client credentials when configured and shaping provider responses into dictionaries.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `OPENSKY_API_CLIENT_ID`, `OPENSKY_API_CLIENT_SECRET`, `OPENSKY_API_CREDENTIALS`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_icao24.py`

```python
from scripts.validate_icao24 import validate_icao24
```

```python
validate_icao24( icao24: str ) -> str:
```

Validate an aircraft address.

Purpose:
   Trim and lowercase the input and require six hexadecimal characters.

Args:
   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.

Returns:
   str: Normalized aircraft address.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_airport.py`

```python
from scripts.validate_airport import validate_airport
```

```python
validate_airport( airport: str ) -> str:
```

Validate an airport code.

Purpose:
   Trim and uppercase the input and require four letters or digits.

Args:
   airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.

Returns:
   str: Normalized airport code.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_time_range.py`

```python
from scripts.validate_time_range import validate_time_range
```

```python
validate_time_range( begin: int, end: int ) -> Tuple[ int, int ]:
```

Validate a flight query interval.

Purpose:
   Validate both epoch values and require begin strictly less than end.

Args:
   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
       are rejected.
   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
       rejected.

Returns:
   Tuple[int, int]: Original accepted beginning and ending epoch seconds.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_bbox.py`

```python
from scripts.validate_bbox import validate_bbox
```

```python
validate_bbox( lamin: float, lomin: float, lamax: float, lomax: float ) -> Tuple[ float, float, float, float ]:
```

Validate a geographic bounding box.

Purpose:
   Validate all four coordinates and require strict increasing latitude and longitude
   bounds.

Args:
   lamin (float): Finite minimum latitude from -90 through 90 degrees; booleans are
       rejected.
   lomin (float): Finite minimum longitude from -180 through 180 degrees; booleans are
       rejected.
   lamax (float): Finite maximum latitude from -90 through 90 degrees, greater than lamin;
       booleans are rejected.
   lomax (float): Finite maximum longitude from -180 through 180 degrees, greater than
       lomin; booleans are rejected.

Returns:
   Tuple[float, float, float, float]: Original accepted minimum latitude, minimum
       longitude, maximum latitude, and maximum longitude.

Raises:
   Exception: Raised when the supplied value fails validation.

### `normalize_states.py`

```python
from scripts.normalize_states import normalize_states
```

```python
normalize_states( payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
```

Shape OpenSky aircraft state vectors.

Purpose:
   Map the first seventeen positional state-vector fields to named dictionary keys, trim
   callsigns, use None for missing positions, and skip non-list entries. Additional
   positional fields are not retained.

Args:
   payload (Dict[str, Any] | None): Decoded state response object or None.

Returns:
   Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
       dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `normalize_flights.py`

```python
from scripts.normalize_flights import normalize_flights
```

```python
normalize_flights( payload: List[ Dict[ str, Any ] ] | None, mode: str ) -> Dict[ str, Any ] | None:
```

Shape OpenSky flight records.

Purpose:
   Skip non-dictionary records and map provider fields to named keys for aircraft,
   callsign, first and last seen times, estimated airports, distances and candidate counts.

Args:
   payload (List[Dict[str, Any]] | None): Decoded flight records or None.
   mode (str): Operation label included in the result.

Returns:
   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `normalize_track.py`

```python
from scripts.normalize_track import normalize_track
```

```python
normalize_track( payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
```

Shape an OpenSky aircraft track.

Purpose:
   Map path array positions to time, coordinates, barometric altitude, heading and ground
   status, skip non-list entries, and retain track metadata. Return empty items and None
   metadata for falsey payloads.

Args:
   payload (Dict[str, Any] | None): Decoded track object or None.

Returns:
   Dict[str, Any]: Mode, aircraft address, callsign, start and end times, count, and
       normalized track-point dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_states.py`

```python
from scripts.fetch_states import fetch_states
```

```python
fetch_states( icao24: str='', time_value: int=None, lamin: float | None=None, lomin: float | None=None, lamax: float | None=None, lomax: float | None=None, extended: bool=False ) -> Dict[ str, Any ] | None:
```

Retrieve OpenSky aircraft state vectors.

Purpose:
   Apply optional aircraft address and epoch filters, require all four geographic bounds
   when any is supplied, submit extended=1 for truthy extended values, request state
   vectors and normalize the response.

Args:
   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
       Defaults to an empty string; omit for all aircraft.
   time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
       Defaults to None.
   lamin (float | None): Finite minimum latitude from -90 through 90 degrees; booleans are
       rejected. Defaults to None; all four bounds must be supplied together or omitted.
   lomin (float | None): Finite minimum longitude from -180 through 180 degrees; booleans
       are rejected. Defaults to None; all four bounds must be supplied together or
       omitted.
   lamax (float | None): Finite maximum latitude from -90 through 90 degrees, greater than
       lamin; booleans are rejected. Defaults to None; all four bounds must be supplied
       together or omitted.
   lomax (float | None): Finite maximum longitude from -180 through 180 degrees, greater
       than lomin; booleans are rejected. Defaults to None; all four bounds must be
       supplied together or omitted.
   extended (bool): When truthy, submit extended=1. Defaults to False.

Returns:
   Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
       dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_flights_aircraft.py`

```python
from scripts.fetch_flights_aircraft import fetch_flights_aircraft
```

```python
fetch_flights_aircraft( icao24: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
```

Retrieve historical flights for an aircraft.

Purpose:
   Validate aircraft address and epoch range, enforce a maximum interval of 172800 seconds,
   request aircraft flights, and normalize records.

Args:
   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
       are rejected.
   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
       rejected. Interval cannot exceed two days.

Returns:
   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_arrivals_airport.py`

```python
from scripts.fetch_arrivals_airport import fetch_arrivals_airport
```

```python
fetch_arrivals_airport( airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
```

Retrieve historical arrivals at an airport.

Purpose:
   Validate airport code and epoch range, enforce a maximum interval of 172800 seconds,
   request arrivals, and normalize records.

Args:
   airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
       are rejected.
   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
       rejected. Interval cannot exceed two days.

Returns:
   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_departures_airport.py`

```python
from scripts.fetch_departures_airport import fetch_departures_airport
```

```python
fetch_departures_airport( airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
```

Retrieve historical departures from an airport.

Purpose:
   Validate airport code and epoch range, request departures, and normalize records. No
   maximum interval is enforced locally.

Args:
   airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
       are rejected.
   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
       rejected.

Returns:
   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_track_aircraft.py`

```python
from scripts.fetch_track_aircraft import fetch_track_aircraft
```

```python
fetch_track_aircraft( icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None:
```

Retrieve an aircraft track.

Purpose:
   Validate the aircraft address and optional epoch, use zero when time_value is None,
   request the track endpoint, and normalize path records.

Args:
   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
   time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
       Defaults to None. None is submitted as zero.

Returns:
   Dict[str, Any]: Mode, aircraft address, callsign, start and end times, count, and
       normalized track-point dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
