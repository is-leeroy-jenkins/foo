# global-health — Tool reference

Retrieve the WHO indicator metadata registry page or query the configured GHO API endpoint, decoding JSON responses and retaining non-JSON content as HTML or text.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `WHO_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_query_path.py`

```python
from scripts.normalize_query_path import normalize_query_path
```

```python
normalize_query_path( query_path: str ) -> str:
```

Normalize a relative GHO query path.

Purpose:
   Trim whitespace and leading slashes, then reject empty paths, full HTTP or HTTPS URLs,
   and any parent-directory markers.

Args:
   query_path (str): Nonblank relative query path; leading slashes and surrounding
       whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
       rejected.

Returns:
   str: Accepted normalized relative query path.

Raises:
   Exception: Raised when the path is missing or fails the path checks.

### `fetch_indicator_registry.py`

```python
from scripts.fetch_indicator_registry import fetch_indicator_registry
```

```python
fetch_indicator_registry( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve the WHO indicator metadata registry.

Purpose:
   Request the registry webpage with the configured key header when present. Decode JSON
   when the content type includes application/json; otherwise retain response text under
   html.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, empty parameters, and decoded JSON or an HTML
       dictionary.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_athena.py`

```python
from scripts.fetch_athena import fetch_athena
```

```python
fetch_athena( query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve GHO API data using a relative path.

Purpose:
   Normalize the query path, attach the requested $format parameter and configured key
   header when present, and issue a GET request. Decode JSON for application/json
   responses; otherwise retain response text.

Args:
   query_path (str): Nonblank relative query path; leading slashes and surrounding
       whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
       rejected.
   fmt (str): Nonblank provider output format passed as $format. Defaults to 'json'.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or a text
       dictionary.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
