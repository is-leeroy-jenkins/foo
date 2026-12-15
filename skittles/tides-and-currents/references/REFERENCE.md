# Tides And Currents — Reference

Retrieve station metadata, water-level observations, or tide predictions using NOAA metadata and data endpoints, validated station and date arguments, and selectable datum, units and time zone.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import TidesAndCurrents

provider = TidesAndCurrents( )
result = provider.fetch_station( station_id='8594900' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
TidesAndCurrents( )
```

## Supported operations

### `fetch_station`

```python
fetch_station( self, station_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve NOAA station metadata.

Purpose:
   Validate station ID, request its metadata JSON endpoint, shape one station row, and
   package the response.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_water_level`

```python
fetch_water_level( self, station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve water-level observations.

Purpose:
   Validate station, dates, datum, units and timezone; request the water_level product and
   shape the returned observation records.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   begin_date (str): Valid calendar date in YYYYMMDD format.
   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
       Defaults to 'MLLW'.
   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_tide_predictions`

```python
fetch_tide_predictions( self, station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve tide predictions.

Purpose:
   Validate station, dates, datum, units, timezone and interval; request the predictions
   product and shape the returned records.

Args:
   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
       hyphens after trimming.
   begin_date (str): Valid calendar date in YYYYMMDD format.
   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
       Defaults to 'MLLW'.
   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
   interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to
       'hilo'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
       and raw response.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
