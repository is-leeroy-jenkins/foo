# Google Maps — Reference

Perform forward and reverse geocoding, validate postal address lines, and retrieve the first available route using configured Google credentials.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `GOOGLE_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GoogleMaps

provider = GoogleMaps( )
result = provider.geocode_location( address='Washington, DC' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GoogleMaps( )
```

## Supported operations

### `geocode_location`

```python
geocode_location( self, address: str ) -> Tuple[ float, float ]:
```

Resolve an address to geographic coordinates.

Purpose:
   Submit an address to the Geocoding API, check HTTP and provider status, select the first
   result, and store its latitude and longitude.

Args:
   address (str): Nonblank address or location text.

Returns:
   Tuple[float, float]: Latitude followed by longitude in decimal degrees.

Raises:
   Error: Raised when validation, HTTP retrieval, provider status, response structure, or
       coordinate extraction fails.

### `geocode_coordinates`

```python
geocode_coordinates( self, lat: float, long: float ) -> str | None:
```

Resolve geographic coordinates to an address.

Purpose:
   Submit the latitude and longitude to the Geocoding API and retain the formatted address
   from the first returned result.

Args:
   lat (float): Latitude in decimal degrees.
   long (float): Longitude in decimal degrees.

Returns:
   str: Formatted address from the first result, or an empty string if that result has no
       formatted address.

Raises:
   Error: Raised when validation, HTTP retrieval, JSON decoding, or address extraction fails,
       including when no results are returned.

### `validate_address`

```python
validate_address( self, address: List[ str ] ) -> Dict[ Any, Any ] | None:
```

Submit postal address lines for validation.

Purpose:
   Send the supplied address lines as JSON to the Address Validation API and retain its
   decoded response.

Args:
   address (List[str]): Nonempty list of postal address lines.

Returns:
   Dict[Any, Any]: Decoded Address Validation API response, including any provider validation
       findings.

Raises:
   Error: Raised when validation, HTTP retrieval, or JSON decoding fails.

### `request_directions`

```python
request_directions( self, origin: str, destination: str, mode: str='driving' ) -> Dict[ str, Any ] | None:
```

Retrieve directions between two locations.

Purpose:
   Submit origin, destination, and travel mode to the Directions API and retain the first
   route when one is available.

Args:
   origin (str): Nonblank starting location.
   destination (str): Nonblank destination location.
   mode (str): Nonblank provider travel mode. Defaults to 'driving'.

Returns:
   Dict[str, Any]: First route dictionary, or an empty dictionary when no route is returned.

Raises:
   Error: Raised when validation, HTTP retrieval, JSON decoding, or route extraction fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
