# Uv Index — Reference

Retrieve EPA UV Index forecasts by ZIP code or city and state using encoded location paths, shape records and summarize the maximum finite UV value.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import UvIndex

provider = UvIndex( )
result = provider.fetch_daily_zip( zip_code='20001' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
UvIndex( )
```

## Supported operations

### `fetch_daily_zip`

```python
fetch_daily_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve daily UV forecasts by ZIP code.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA daily
   endpoint, and shape and summarize the returned records.

Args:
   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_daily_city_state`

```python
fetch_daily_city_state( self, city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve daily UV forecasts by city and state.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA daily
   endpoint, and shape and summarize the returned records.

Args:
   city (str): Nonblank city name without forward or backward path separators.
   state (str): Two-letter alphabetic state code after trimming and uppercasing.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_hourly_zip`

```python
fetch_hourly_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve hourly UV forecasts by ZIP code.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA hourly
   endpoint, and shape and summarize the returned records.

Args:
   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_hourly_city_state`

```python
fetch_hourly_city_state( self, city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve hourly UV forecasts by city and state.

Purpose:
   Validate the location, encode its values as URL path segments, request the EPA hourly
   endpoint, and shape and summarize the returned records.

Args:
   city (str): Nonblank city name without forward or backward path separators.
   state (str): Two-letter alphabetic state code after trimming and uppercasing.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
