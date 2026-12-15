# Open Sky — Reference

Retrieve aircraft state vectors, historical aircraft flights, airport arrivals and departures, and aircraft tracks through OpenSky API endpoints, using OAuth2 client credentials when configured and shaping provider responses into dictionaries.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `OPENSKY_API_CLIENT_ID`, `OPENSKY_API_CLIENT_SECRET`, `OPENSKY_API_CREDENTIALS`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import OpenSky

provider = OpenSky( )
result = provider.fetch_states( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
OpenSky( )
```

## Supported operations

### `fetch_states`

```python
fetch_states( self, icao24: str='', time_value: int=None, lamin: float | None=None, lomin: float | None=None, lamax: float | None=None, lomax: float | None=None, extended: bool=False ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_flights_aircraft`

```python
fetch_flights_aircraft( self, icao24: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_arrivals_airport`

```python
fetch_arrivals_airport( self, airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_departures_airport`

```python
fetch_departures_airport( self, airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_track_aircraft`

```python
fetch_track_aircraft( self, icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
