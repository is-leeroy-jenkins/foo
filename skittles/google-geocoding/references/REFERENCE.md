# Google Geocoding — Reference

Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `GOOGLE_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GoogleGeocoding

provider = GoogleGeocoding( )
result = provider.fetch_forward( query='Washington, DC' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GoogleGeocoding( )
```

## Supported operations

### `fetch_forward`

```python
fetch_forward( self, query: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
```

Geocode an address or location query.

Purpose:
   Submit the query as the address parameter with the requested language and optional
   region.

Args:
   query (str): Nonblank address or location query.
   language (str): Requested response language. Defaults to 'en'.
   region (str): Optional region bias passed to the provider. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
       results list, and raw decoded response.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_reverse`

```python
fetch_reverse( self, latitude: float, longitude: float, language: str='en', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
```

Reverse-geocode geographic coordinates.

Purpose:
   Validate finite geographic coordinates, construct the latlng parameter, and attach
   optional result and location type filters.

Args:
   latitude (float): Finite latitude in decimal degrees, from -90 through 90.
   longitude (float): Finite longitude in decimal degrees, from -180 through 180.
   language (str): Requested response language. Defaults to 'en'.
   result_type (str): Optional reverse-geocoding result type filter. Defaults to an empty
       string.
   location_type (str): Optional reverse-geocoding location type filter. Defaults to an
       empty string.
   time (int): HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
       results list, and raw decoded response.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_place`

```python
fetch_place( self, place_id: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
```

Geocode a Google place identifier.

Purpose:
   Submit a place identifier with the requested language and optional region.

Args:
   place_id (str): Nonblank Google place identifier.
   language (str): Requested response language. Defaults to 'en'.
   region (str): Optional region bias passed to the provider. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
       results list, and raw decoded response.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
