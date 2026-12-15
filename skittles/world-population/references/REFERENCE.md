# world-population — Tool reference

Request the configured WorldPop REST catalog, catalog search, or relative asset endpoint and retain JSON or textual content with response metadata.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_asset_path.py`

```python
from scripts.normalize_asset_path import normalize_asset_path
```

```python
normalize_asset_path( asset_path: str ) -> str:
```

Normalize a relative resource path.

Purpose:
   Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP
   or HTTPS URL, or parent-directory markers.

Args:
   asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.

Returns:
   str: Accepted normalized relative path.

Raises:
   Exception: Raised when the path is missing or fails the path checks.

### `fetch_catalog.py`

```python
from scripts.fetch_catalog import fetch_catalog
```

```python
fetch_catalog( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve WorldPop REST catalog content.

Purpose:
   Request the REST base URL without query parameters and decode JSON or retain the
   response under html.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
       response dictionary.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `search_catalog.py`

```python
from scripts.search_catalog import search_catalog
```

```python
search_catalog( query: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Search the configured WorldPop catalog.

Purpose:
   Validate nonblank search text and pagination, request the REST search path with q, page,
   and page_size, and decode JSON or retain text.

Args:
   query (str): Nonblank catalog search text. Defaults to an empty string, which must be
       replaced.
   page (int): One-based page number. Defaults to 1.
   page_size (int): Page size from 1 through 500. Defaults to 25.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
       response dictionary.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_raster_metadata.py`

```python
from scripts.fetch_raster_metadata import fetch_raster_metadata
```

```python
fetch_raster_metadata( asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve content for a relative raster asset path.

Purpose:
   Normalize the asset path, append it to the REST base URL, and request JSON or textual
   metadata.

Args:
   asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
       response dictionary.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
