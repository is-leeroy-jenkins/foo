# google-maps — Tool reference

Perform forward and reverse geocoding, validate postal address lines, and retrieve the first available route using configured Google credentials.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOOGLE_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `geocode_location.py`

```python
from scripts.geocode_location import geocode_location
```

```python
geocode_location( address: str ) -> Tuple[ float, float ]:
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
   Exception: Raised when validation, HTTP retrieval, provider status, response structure, or
       coordinate extraction fails.

### `geocode_coordinates.py`

```python
from scripts.geocode_coordinates import geocode_coordinates
```

```python
geocode_coordinates( lat: float, long: float ) -> str | None:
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
   Exception: Raised when validation, HTTP retrieval, JSON decoding, or address extraction fails,
       including when no results are returned.

### `validate_address.py`

```python
from scripts.validate_address import validate_address
```

```python
validate_address( address: List[ str ] ) -> Dict[ Any, Any ] | None:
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
   Exception: Raised when validation, HTTP retrieval, or JSON decoding fails.

### `request_directions.py`

```python
from scripts.request_directions import request_directions
```

```python
request_directions( origin: str, destination: str, mode: str='driving' ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when validation, HTTP retrieval, JSON decoding, or route extraction fails.
