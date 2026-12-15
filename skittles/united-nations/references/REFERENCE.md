# united-nations — Tool reference

Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_query_path.py`

```python
from scripts.normalize_query_path import normalize_query_path
```

```python
normalize_query_path( query_path: str ) -> str:
```

Normalize a relative resource path.

Purpose:
   Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP
   or HTTPS URL, or parent-directory markers.

Args:
   query_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.

Returns:
   str: Accepted normalized relative path.

Raises:
   Exception: Raised when the path is missing or fails the path checks.

### `fetch_datasets.py`

```python
from scripts.fetch_datasets import fetch_datasets
```

```python
fetch_datasets( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve content from the configured UNdata catalog URL.

Purpose:
   Send a GET request to the download handler without query parameters; decode
   application/json or text/json responses, otherwise retain response text.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
       response dictionary.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_sdmx_query.py`

```python
from scripts.fetch_sdmx_query import fetch_sdmx_query
```

```python
fetch_sdmx_query( query_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve content using an appended UNdata query path.

Purpose:
   Normalize the relative query path, append it to the configured download-handler URL, and
   issue a GET request. Decode JSON content or retain response text.

Args:
   query_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
       response dictionary.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
