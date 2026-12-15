# Health Data — Reference

Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `HEALTHDATA_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import HealthData

# Set these to the portal domain and dataset ID selected for the task.
domain = 'healthdata.gov'
dataset_id = 'REPLACE_WITH_DATASET_ID'

provider = HealthData( )
result = provider.fetch_rows( domain=domain, dataset_id=dataset_id, limit=5 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
HealthData( )
```

## Supported operations

### `fetch_metadata`

```python
fetch_metadata( self, domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve dataset metadata.

Purpose:
   Normalize the domain and dataset identifier, construct the metadata endpoint, attach the
   application token if configured, issue a GET request, and decode JSON.

Args:
   domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
       dot is required.
   dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
       removed.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, empty query parameters, and decoded metadata.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_rows`

```python
fetch_rows( self, domain: str, dataset_id: str, select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve dataset rows.

Purpose:
   Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses,
   issue a GET request with the configured application token when present, and package the
   decoded response.

Args:
   domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
       dot is required.
   dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
       removed.
   select (str): Optional SoQL selection expression. Defaults to an empty string.
   where (str): Optional SoQL filtering expression. Defaults to an empty string.
   order (str): Optional SoQL ordering expression. Defaults to an empty string.
   group (str): Optional SoQL grouping expression. Defaults to an empty string.
   limit (int): Requested row limit from 1 through 50000. Defaults to 25.
   offset (int): Nonnegative row offset. Defaults to 0.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, response URL, submitted parameters, decoded data, and count equal
       to the list length or zero for non-list payloads.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
