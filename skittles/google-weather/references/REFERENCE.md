# Google Weather — Reference

Geocode addresses through GoogleMaps and retrieve current conditions, hourly and daily forecasts, hourly history, or public weather alerts. Preserve the decoded provider object and request metadata while omitting the API key from returned parameters.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `GOOGLE_WEATHER_API_KEY`, `GOOGLE_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GoogleWeather

provider = GoogleWeather( )
result = provider.fetch_current( address='Washington, DC' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GoogleWeather( )
```

## Supported operations

### `fetch_current`

```python
fetch_current( self, address: str, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve current weather conditions.

Purpose:
   Resolve the address and request current conditions using the specified measurement system
   and language.

Args:
   address (str): Nonblank location or address to geocode.
   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
   language_code (str): Nonblank response language code. Defaults to 'en'.
   time (int): Weather HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
       key, and decoded weather data.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_hourly_forecast`

```python
fetch_hourly_forecast( self, address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve an hourly weather forecast.

Purpose:
   Validate the forecast horizon, geocode the address, and request hourly forecast data.

Args:
   address (str): Nonblank location or address to geocode.
   hours (int): Forecast horizon from 1 through 240 hours. Defaults to 24.
   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
   language_code (str): Nonblank response language code. Defaults to 'en'.
   time (int): Weather HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
       key, and decoded weather data.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_daily_forecast`

```python
fetch_daily_forecast( self, address: str, days: int=5, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve a daily weather forecast.

Purpose:
   Validate the forecast horizon, geocode the address, and request daily forecast data.

Args:
   address (str): Nonblank location or address to geocode.
   days (int): Forecast horizon from 1 through 10 days. Defaults to 5.
   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
   language_code (str): Nonblank response language code. Defaults to 'en'.
   time (int): Weather HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
       key, and decoded weather data.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_hourly_history`

```python
fetch_hourly_history( self, address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
```

Retrieve historical hourly weather.

Purpose:
   Validate the historical horizon, geocode the address, and request hourly weather history.

Args:
   address (str): Nonblank location or address to geocode.
   hours (int): Historical horizon from 1 through 24 hours. Defaults to 24.
   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
   language_code (str): Nonblank response language code. Defaults to 'en'.
   time (int): Weather HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
       key, and decoded weather data.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_alerts`

```python
fetch_alerts( self, address: str, language_code: str='en', time: int=10 ) -> (Dict[ str, Any ] | None):
```

Retrieve public weather alerts.

Purpose:
   Resolve the address and request public alerts in the selected language.

Args:
   address (str): Nonblank location or address to geocode.
   language_code (str): Nonblank response language code. Defaults to 'en'.
   time (int): Weather HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
       key, and decoded weather data.

Raises:
   Error: Raised when input validation, provider retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
