# United Nations — Reference

Retrieve content from the configured UNdata download handler or an appended relative query path, decoding JSON responses and preserving other content as text.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import UnitedNations

provider = UnitedNations( )
result = provider.fetch_datasets( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
UnitedNations( )
```

## Supported operations

### `fetch_datasets`

```python
fetch_datasets( self, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_sdmx_query`

```python
fetch_sdmx_query( self, query_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
