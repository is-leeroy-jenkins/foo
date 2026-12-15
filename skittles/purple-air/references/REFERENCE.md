# Purple Air — Reference

Retrieve sensor lists within a geographic bounding box or individual sensor details, validate filters and field selection, and package shaped air-quality records and PM2.5 summaries.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `PURPLEAIR_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import PurpleAir

provider = PurpleAir( )
result = provider.fetch_sensors( nwlng=-77.2, nwlat=39.0, selng=-76.9, selat=38.8 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
PurpleAir( )
```

## Supported operations

### `fetch_sensors`

```python
fetch_sensors( self, nwlng: float, nwlat: float, selng: float, selat: float, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_sensor`

```python
fetch_sensor( self, sensor_index: int, fields: str='', time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
