# Internet Archive — Reference

Construct search expressions with optional media-type and collection filters, request selected metadata fields, and return decoded advanced-search results.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import InternetArchive

provider = InternetArchive( )
result = provider.fetch( keywords='public domain', rows=3 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
InternetArchive( )
```

## Supported operations

### `fetch`

```python
fetch( self, keywords: str, fields: List[ str ] | None = None, rows: int=10, page: int=1, sort: str='downloads desc', media_type: str='', collection: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
