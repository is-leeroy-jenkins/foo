# national-map — Tool reference

Retrieve dataset metadata and product search results through TNMAccess v1, apply geographic and paging filters, and shape records with download and metadata URLs.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_bbox.py`

```python
from scripts.validate_bbox import validate_bbox
```

```python
validate_bbox( bbox: str ) -> str:
```

Validate and serialize geographic bounds.

Purpose:
   Allow an empty selection; otherwise parse four finite coordinates, check geographic
   ranges and strict axis ordering, and serialize the numeric values.

Args:
   bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
       -180 through 180 and latitude within -90 through 90, with strictly increasing
       bounds.

Returns:
   str: Comma-separated floating-point bounds, or an empty string.

Raises:
   Exception: Raised when the bounds cannot be parsed or violate geographic constraints.

### `coalesce_records.py`

```python
from scripts.coalesce_records import coalesce_records
```

```python
coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Extract dictionary records from a response.

Purpose:
   Filter list payloads to dictionaries, select the first list under items, datasets, data,
   results, or products in a dictionary payload, or wrap a standalone dictionary. Return an
   empty list for other payloads.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Extracted dictionary records.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_dataset_rows.py`

```python
from scripts.shape_dataset_rows import shape_dataset_rows
```

```python
shape_dataset_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape dataset metadata records.

Purpose:
   Extract dataset identifier, tag, name, category, type, and description using alternate
   provider field names.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented dataset metadata rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `shape_product_rows.py`

```python
from scripts.shape_product_rows import shape_product_rows
```

```python
shape_product_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape product metadata records.

Purpose:
   Extract title, dataset, format, publication date, size, download and metadata URLs, and
   bounding box using alternate provider field names.

Args:
   records (List[Dict[str, Any]]): Decoded provider record dictionaries.

Returns:
   List[Dict[str, Any]]: Display-oriented product rows.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped TNM records.

Purpose:
   Count rows and retain the first row's title, name or dataset and its dataset field.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_title, and first_dataset.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_datasets.py`

```python
from scripts.fetch_datasets import fetch_datasets
```

```python
fetch_datasets( time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve TNMAccess dataset metadata.

Purpose:
   Request the datasets endpoint, extract records, shape dataset rows, and package the
   result.

Args:
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.

### `fetch_products.py`

```python
from scripts.fetch_products import fetch_products
```

```python
fetch_products( dataset: str='', q: str='', bbox: str='', prod_formats: str='', max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
```

Search TNMAccess products.

Purpose:
   Validate geographic bounds and pagination, attach optional dataset, search and format
   filters, retrieve products, and shape metadata rows.

Args:
   dataset (str): Optional dataset filter. Defaults to an empty string.
   q (str): Optional search expression. Defaults to an empty string.
   bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
       -180 through 180 and latitude within -90 through 90, with strictly increasing
       bounds. Defaults to an empty string.
   prod_formats (str): Optional product format filter. Defaults to an empty string.
   max_items (int): Requested maximum record count from 1 through 500. Defaults to 25.
   offset (int): Pagination offset from 0 through 10000. Defaults to 0.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when argument validation, retrieval, or response processing fails.
