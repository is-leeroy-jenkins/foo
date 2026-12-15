# wonder — Tool reference

Build local XML request templates for CDC WONDER datasets and submit caller-supplied XML as form data to the configured datarequest endpoint.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_dataset_id.py`

```python
from scripts.normalize_dataset_id import normalize_dataset_id
```

```python
normalize_dataset_id( dataset_id: str ) -> str:
```

Validate a CDC WONDER dataset identifier.

Purpose:
   Require uppercase D followed by one to four digits; preserve the accepted identifier.

Args:
   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
       digits.

Returns:
   str: Original accepted dataset identifier.

Raises:
   Exception: Raised when the supplied value is missing, invalid, or outside the accepted
       constraints.

### `build_template.py`

```python
from scripts.build_template import build_template
```

```python
build_template( dataset_id: str='D76' ) -> str:
```

Build a local XML request template.

Purpose:
   Validate the dataset identifier and construct XML containing data-use acceptance, B_1,
   M_1, and totals parameters. No network request is issued.

Args:
   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
       digits. Defaults to 'D76'.

Returns:
   str: Generated XML request template.

Raises:
   Exception: Raised when dataset validation or template construction fails.

### `fetch_template.py`

```python
from scripts.fetch_template import fetch_template
```

```python
fetch_template( dataset_id: str='D76' ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when validation, retrieval, or response processing fails.

### `submit_query.py`

```python
from scripts.submit_query import submit_query
```

```python
submit_query( dataset_id: str, request_xml: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when validation, retrieval, or response processing fails.
