# World Population — Reference

Request the configured WorldPop REST catalog, catalog search, or relative asset endpoint and retain JSON or textual content with response metadata.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import WorldPopulation

provider = WorldPopulation( )
result = provider.fetch_catalog( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
WorldPopulation( )
```

## Supported operations

### `fetch_catalog`

```python
fetch_catalog( self, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `search_catalog`

```python
search_catalog( self, query: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_raster_metadata`

```python
fetch_raster_metadata( self, asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
