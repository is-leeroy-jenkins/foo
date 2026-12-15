# Satellite Center — Reference

Retrieve observatory and ground-station inventories through SscWs and spacecraft location data through the SSC REST service, retaining the returned dictionaries and checking reported provider status.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import SatelliteCenter

provider = SatelliteCenter( )
result = provider.fetch_observatories( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
SatelliteCenter( )
```

## Supported operations

### `fetch_observatories`

```python
fetch_observatories( self ) -> Dict[ str, Any ] | None:
```

Retrieve the spacecraft observatory inventory.

Purpose:
   Construct SscWs with the current user-agent and timeout, request observatory metadata,
   check the returned dictionary and status, and retain its Observatory records.

Returns:
   Dict[str, Any]: Complete SSC observatory response dictionary.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_ground_stations`

```python
fetch_ground_stations( self ) -> Dict[ str, Any ] | None:
```

Retrieve the ground-station inventory.

Purpose:
   Construct SscWs with the current user-agent and timeout, request ground-station metadata,
   check the returned dictionary and status, and retain its GroundStation records.

Returns:
   Dict[str, Any]: Complete SSC ground-station response dictionary.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_locations`

```python
fetch_locations( self, observatories: str, start_time: str, end_time: str, coordinate_systems: str='gse', resolution_factor: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve spacecraft location data.

Purpose:
   Validate SSC identifiers, coordinate systems, UTC interval, and resolution factor;
   construct the REST endpoint and return its decoded response after checking HTTP and
   provider status.

Args:
   observatories (str): Nonblank comma-separated SSC identifiers containing letters, digits,
       underscores, or hyphens.
   start_time (str): Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before
       end_time.
   end_time (str): Ending UTC timestamp in YYYYMMDDTHHMMSSZ format.
   coordinate_systems (str): Comma-separated coordinate systems: geo, gm, gse, gsm, sm,
       geitod, or geij2000. Defaults to 'gse'.
   resolution_factor (int): Sampling resolution factor of at least 1. Defaults to 1.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Complete decoded SSC spacecraft-location response.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
