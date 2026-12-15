# Open Science — Reference

Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import OpenScience

provider = OpenScience( )
result = provider.fetch_dataset( accession='OSD-1' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
OpenScience( )
```

## Supported operations

### `fetch_dataset`

```python
fetch_dataset( self, accession: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a dataset by accession.

Purpose:
   Validate the accession identifier, build the dataset endpoint, and package the retrieved
   data.

Args:
   accession (str): Nonblank accession containing letters, digits, underscores, or hyphens.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
       text.

Raises:
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_metadata`

```python
fetch_metadata( self, query: str, format_value: str='json', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve dataset metadata.

Purpose:
   Parse the query into parameters, validate and attach the format, and request the
   metadata endpoint.

Args:
   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
       parsed into query parameters.
   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
       text.

Raises:
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_assays`

```python
fetch_assays( self, query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve assay information.

Purpose:
   Parse the query into parameters, validate and attach the format, and request the assays
   endpoint.

Args:
   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
       parsed into query parameters.
   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
       text.

Raises:
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_data`

```python
fetch_data( self, query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve OSDR data.

Purpose:
   Parse the query into parameters, validate and attach the format, and request the data
   endpoint.

Args:
   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
       parsed into query parameters.
   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
       text.

Raises:
   Error: Raised when input validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
