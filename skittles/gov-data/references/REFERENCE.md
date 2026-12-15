# Gov Data — Reference

Search GovInfo publications, retrieve package summaries, and list collection packages using the configured API key and provider pagination controls.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `GOVINFO_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GovData

provider = GovData( )
result = provider.fetch_search( query='annual report' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GovData( )
```

## Supported operations

### `fetch_search`

```python
fetch_search( self, query: str, page_size: int=10, offset_mark: str='*', sort_field: str = 'score', sort_order: str='DESC', time: int=20 ) -> Dict[ str, Any ] | None:
```

Search GovInfo publications.

Purpose:
   Validate query, paging and sorting options, submit a JSON POST to the search endpoint,
   and package the decoded response.

Args:
   query (str): Nonblank GovInfo search expression.
   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
   sort_field (str): score or lastModified. Defaults to 'score'.
   sort_order (str): ASC or DESC. Defaults to 'DESC'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_package_summary`

```python
fetch_package_summary( self, package_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a GovInfo package summary.

Purpose:
   Request the package summary endpoint by package identifier and package its decoded
   response.

Args:
   package_id (str): Nonblank GovInfo package identifier.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_collection`

```python
fetch_collection( self, collection: str, start_date: str, page_size: int=10, offset_mark: str='*', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve GovInfo collection packages.

Purpose:
   Build the collection endpoint using the collection code and start-date path value,
   attach pagination parameters, and package the decoded response.

Args:
   collection (str): Nonblank collection code.
   start_date (str): Nonblank start-date path value passed to GovInfo.
   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
       and decoded provider data.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
