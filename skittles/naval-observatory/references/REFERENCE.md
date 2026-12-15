# Naval Observatory — Reference

Validate the observation date, time, and geographic coordinates, retrieve celestial-navigation data, and package the provider response with the submitted parameters.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import NavalObservatory

provider = NavalObservatory( )
result = provider.fetch_celnav( date_value='2025-01-01', time_value='12:00:00', latitude=38.9, longitude=-77.0 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
NavalObservatory( )
```

## Supported operations

### `fetch_celnav`

```python
fetch_celnav( self, date_value: str, time_value: str, latitude: float, longitude: float, location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when input validation, provider retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
