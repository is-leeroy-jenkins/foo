# health-data — Tool reference

Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying optional SoQL clauses and pagination and sending the configured application token when present.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `HEALTHDATA_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_domain.py`

```python
from scripts.normalize_domain import normalize_domain
```

```python
normalize_domain( domain: str ) -> str:
```

Normalize a portal domain.

Purpose:
   Strip surrounding whitespace, remove HTTP and HTTPS scheme strings and surrounding
   slashes, then require a nonempty value containing a dot.

Args:
   domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
       dot is required.

Returns:
   str: Normalized domain string.

Raises:
   Exception: Raised when the supplied domain is missing or fails the nonempty and dot checks.

### `normalize_dataset_id.py`

```python
from scripts.normalize_dataset_id import normalize_dataset_id
```

```python
normalize_dataset_id( dataset_id: str ) -> str:
```

Normalize a dataset identifier.

Purpose:
   Strip whitespace, remove .json substrings and surrounding slashes, and reject an empty
   result.

Args:
   dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
       removed.

Returns:
   str: Normalized dataset identifier.

Raises:
   Exception: Raised when the identifier is missing or becomes empty.

### `fetch_metadata.py`

```python
from scripts.fetch_metadata import fetch_metadata
```

```python
fetch_metadata( domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_rows.py`

```python
from scripts.fetch_rows import fetch_rows
```

```python
fetch_rows( domain: str, dataset_id: str, select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, retrieval, or response processing fails.
