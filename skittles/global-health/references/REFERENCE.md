# Global Health — Reference

Retrieve the WHO indicator metadata registry page or query the configured GHO API endpoint, decoding JSON responses and retaining non-JSON content as HTML or text.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `WHO_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GlobalHealthData

provider = GlobalHealthData( )
result = provider.fetch_indicator_registry( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GlobalHealthData( )
```

## Supported operations

### `fetch_indicator_registry`

```python
fetch_indicator_registry( self, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_athena`

```python
fetch_athena( self, query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
