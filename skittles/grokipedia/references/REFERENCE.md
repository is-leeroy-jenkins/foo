# Grokipedia — Reference

Invoke GrokipediaClient search and get_page operations and package their responses with request metadata and a configured-key indicator.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `XAI_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import Grokipedia

provider = Grokipedia( )
result = provider.fetch_search( query='astronomy' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
Grokipedia( )
```

## Supported operations

### `fetch_search`

```python
fetch_search( self, query: str, limit: int=12, offset: int=0 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_page`

```python
fetch_page( self, page: str, include_content: bool=True ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
