# google-weather — Tool reference

Geocode addresses through GoogleMaps and retrieve current conditions, hourly and daily forecasts, hourly history, or public weather alerts. Preserve the decoded provider object and request metadata while omitting the API key from returned parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOOGLE_WEATHER_API_KEY`, `GOOGLE_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `resolve_coordinates.py`

```python
from scripts.resolve_coordinates import resolve_coordinates
```

```python
resolve_coordinates( address: str ) -> Tuple[ float, float ]:
```

Resolve an address to coordinates.

Purpose:
   Delegate forward geocoding to GoogleMaps and retain the resolved geographic coordinates.

Args:
   address (str): Nonblank location or address to geocode.

Returns:
   Tuple[float, float]: Latitude followed by longitude in decimal degrees.

Raises:
   Exception: Raised when validation or geocoding fails.

### `fetch_current.py`

```python
from scripts.fetch_current import fetch_current
```

```python
fetch_current( address: str, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_hourly_forecast.py`

```python
from scripts.fetch_hourly_forecast import fetch_hourly_forecast
```

```python
fetch_hourly_forecast( address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_daily_forecast.py`

```python
from scripts.fetch_daily_forecast import fetch_daily_forecast
```

```python
fetch_daily_forecast( address: str, days: int=5, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_hourly_history.py`

```python
from scripts.fetch_hourly_history import fetch_hourly_history
```

```python
fetch_hourly_history( address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, provider retrieval, or response processing fails.

### `fetch_alerts.py`

```python
from scripts.fetch_alerts import fetch_alerts
```

```python
fetch_alerts( address: str, language_code: str='en', time: int=10 ) -> (Dict[ str, Any ] | None):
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
   Exception: Raised when input validation, provider retrieval, or response processing fails.
