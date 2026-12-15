# Usgs Water Data — Reference

Retrieve monitoring locations, time-series metadata, and latest continuous or daily observations through collection items endpoints, shape records, and package summaries and raw responses.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `USGS_WATERDATA_API_KEY`, `USGS_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import USGSWaterData

provider = USGSWaterData( )
result = provider.fetch_monitoring_locations( limit=5 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
USGSWaterData( )
```

## Supported operations

### `fetch_monitoring_locations`

```python
fetch_monitoring_locations( self, monitoring_location_id: str='', state_code: str='', county_code: str='', site_type: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve monitoring locations.

Purpose:
   Request the monitoring-locations collection using optional geographic and site filters,
   extract records, and shape location metadata.

Args:
   monitoring_location_id (str): Optional monitoring location identifier. Defaults to an
       empty string.
   state_code (str): Optional state code. Defaults to an empty string.
   county_code (str): Optional county code. Defaults to an empty string.
   site_type (str): Optional site type. Defaults to an empty string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_time_series_metadata`

```python
fetch_time_series_metadata( self, monitoring_location_id: str='', parameter_code: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve time-series metadata.

Purpose:
   Request the time-series-metadata collection using a required monitoring location
   identifier, optional parameter code and validated limit, then shape time-series metadata
   records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_latest_continuous`

```python
fetch_latest_continuous( self, monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest continuous observations.

Purpose:
   Request the latest-continuous collection using a required monitoring location
   identifier, optional parameter code and validated limit, then shape latest observation
   records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_latest_daily`

```python
fetch_latest_daily( self, monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest daily observations.

Purpose:
   Request the latest-daily collection using a required monitoring location identifier,
   optional parameter code and validated limit, then shape latest observation records.

Args:
   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
       string; required for time-series metadata and latest-value modes.
   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
       string.
   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
       rows, and raw provider payload.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
