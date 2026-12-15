# Nasa Firms — Reference

Retrieve CSV area detections and sensor data-availability records through NASA FIRMS, validate source and geographic filters, shape records, and redact the map-key path segment in returned URLs.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `FIRMS_MAP_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import Firms

provider = Firms( )
result = provider.fetch_data_availability( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
Firms( )
```

## Supported operations

### `fetch_area`

```python
fetch_area( self, source: str, area_coordinates: str='world', day_range: int=1, date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve FIRMS area fire-detection records.

Purpose:
   Validate source, geographic selector, integer day range and optional date; construct the
   authenticated area CSV path, retrieve and parse records, and package the response.

Args:
   source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
       VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.
   area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
       bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
       with strictly increasing axes. Defaults to 'world'.
   day_range (int): Integer from 1 through 5; booleans are rejected. Defaults to 1.
   date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
       string.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
       summary, shaped rows, and raw CSV text.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_data_availability`

```python
fetch_data_availability( self, sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve FIRMS sensor data availability.

Purpose:
   Validate sensor, construct the authenticated data_availability CSV path, retrieve and
   parse records, and package the result.

Args:
   sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
       and uppercased. Defaults to 'ALL'.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
       summary, shaped rows, and raw CSV text.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
