# open-science — Tool reference

Retrieve dataset accession records and metadata, assay, or data queries from the OSDR biodata API. Package JSON or textual responses with their endpoint and query parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_format.py`

```python
from scripts.validate_format import validate_format
```

```python
validate_format( format_value: str ) -> str:
```

Validate the requested output format.

Purpose:
   Check that the supplied format is one of json, csv, tsv, or browser.

Args:
   format_value (str): Response format: json, csv, tsv, or browser.

Returns:
   str: Original accepted format string.

Raises:
   Exception: Raised when the format is missing or unsupported.

### `coerce_response.py`

```python
from scripts.coerce_response import coerce_response
```

```python
coerce_response( response: requests.Response ) -> Dict[ str, Any ] | str:
```

Decode an OSDR HTTP response.

Purpose:
   Decode JSON directly for application/json content; otherwise attempt JSON decoding and
   fall back to response text.

Args:
   response (requests.Response): HTTP response to decode.

Returns:
   Dict[str, Any] | str: Decoded JSON value or response text; JSON may also have other
       JSON-compatible types.

Raises:
   Exception: Raised when response processing fails outside the text fallback.

### `fetch_dataset.py`

```python
from scripts.fetch_dataset import fetch_dataset
```

```python
fetch_dataset( accession: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_metadata.py`

```python
from scripts.fetch_metadata import fetch_metadata
```

```python
fetch_metadata( query: str, format_value: str='json', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_assays.py`

```python
from scripts.fetch_assays import fetch_assays
```

```python
fetch_assays( query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_data.py`

```python
from scripts.fetch_data import fetch_data
```

```python
fetch_data( query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Exception: Raised when input validation, retrieval, or response processing fails.
