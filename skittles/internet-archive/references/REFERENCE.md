# internet-archive — Tool reference

Construct search expressions with optional media-type and collection filters, request selected metadata fields, and return decoded advanced-search results.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `build_query.py`

```python
from scripts.build_query import build_query
```

```python
build_query( keywords: str, media_type: str='', collection: str='' ) -> str:
```

Construct an advanced-search expression.

Purpose:
   Wrap the stripped keyword expression in parentheses and append nonblank media-type and
   collection clauses using AND.

Args:
   keywords (str): Nonblank Internet Archive search expression.
   media_type (str): Optional media-type filter. Defaults to an empty string.
   collection (str): Optional collection filter. Defaults to an empty string.

Returns:
   str: Combined Internet Archive search expression.

Raises:
   Exception: Raised when validation or query construction fails.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( keywords: str, fields: List[ str ] | None = None, rows: int=10, page: int=1, sort: str='downloads desc', media_type: str='', collection: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Search Internet Archive metadata.

Purpose:
   Validate paging, select default or caller-supplied fields, construct the search
   expression, request JSON, and return it with operation metadata.

Args:
   keywords (str): Nonblank Internet Archive search expression.
   fields (List[str] | None): Nonempty list of metadata fields; defaults to None to use
       instance defaults.
   rows (int): Records per page from 1 through 100. Defaults to 10.
   page (int): One-based page number of at least 1. Defaults to 1.
   sort (str): Provider sort expression. Defaults to 'downloads desc'.
   media_type (str): Optional media-type filter. Defaults to an empty string.
   collection (str): Optional collection filter. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Advanced-search mode, endpoint URL, request parameters, and decoded JSON
       data.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
