# grokipedia — Tool reference

Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `XAI_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch_search.py`

```python
from scripts.fetch_search import fetch_search
```

```python
fetch_search( query: str, limit: int=12, offset: int=0 ) -> Dict[ str, Any ] | None:
```

Search Grokipedia pages.

Purpose:
   Validate required search arguments, instantiate GrokipediaClient without explicit
   credentials, invoke search, and package its response.

Args:
   query (str): Nonblank Grokipedia search text.
   limit (int): Requested search result count. Defaults to 12.
   offset (int): Search result offset. Defaults to 0.

Returns:
   Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
       configuration indicator, and client response.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_page.py`

```python
from scripts.fetch_page import fetch_page
```

```python
fetch_page( page: str, include_content: bool=True ) -> Dict[ str, Any ] | None:
```

Retrieve a Grokipedia page.

Purpose:
   Validate the page and content flag, instantiate GrokipediaClient without explicit
   credentials, invoke get_page, and package its response.

Args:
   page (str): Nonblank page identifier passed to get_page.
   include_content (bool): Request page content. Defaults to True.

Returns:
   Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
       configuration indicator, and client response.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
