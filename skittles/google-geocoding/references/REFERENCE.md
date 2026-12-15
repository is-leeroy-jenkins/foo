# google-geocoding — Tool reference

Perform forward address, reverse coordinate, and place identifier geocoding, preserving the complete decoded response and excluding the API key from returned request parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOOGLE_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch_forward.py`

```python
from scripts.fetch_forward import fetch_forward
```

```python
fetch_forward( query: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_reverse.py`

```python
from scripts.fetch_reverse import fetch_reverse
```

```python
fetch_reverse( latitude: float, longitude: float, language: str='en', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_place.py`

```python
from scripts.fetch_place import fetch_place
```

```python
fetch_place( place_id: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.
