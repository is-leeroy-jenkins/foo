# Wonder — Reference

Build local XML request templates for CDC WONDER datasets and submit caller-supplied XML as form data to the configured datarequest endpoint.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import Wonder

provider = Wonder( )
result = provider.fetch_template( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
Wonder( )
```

## Supported operations

### `fetch_template`

```python
fetch_template( self, dataset_id: str='D76' ) -> Dict[ str, Any ] | None:
```

Package a local CDC WONDER request template.

Purpose:
   Build the dataset URL, generate the XML template, and package it with notes about POST
   submission. No metadata is retrieved from the provider.

Args:
   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
       digits. Defaults to 'D76'.

Returns:
   Dict[str, Any]: Template mode, endpoint URL, dataset identifier, generated XML, and
       submission notes.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

### `submit_query`

```python
submit_query( self, dataset_id: str, request_xml: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Submit a CDC WONDER XML query.

Purpose:
   Validate the dataset and nonblank XML, POST form data with acceptance of data-use
   restrictions set to true, and retain the raw response text without parsing XML.

Args:
   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
       digits.
   request_xml (str): Nonblank XML request body supplied by the caller.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Query mode, endpoint URL, dataset identifier and acceptance indicator,
       and raw response text under data.xml.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
