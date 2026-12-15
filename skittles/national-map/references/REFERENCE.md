# National Map — Reference

Retrieve dataset metadata and product search results through TNMAccess v1, apply geographic and paging filters, and shape records with download and metadata URLs.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import USGSTheNationalMap

provider = USGSTheNationalMap( )
result = provider.fetch_datasets( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
USGSTheNationalMap( )
```

## Supported operations

### `fetch_datasets`

```python
fetch_datasets( self, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_products`

```python
fetch_products( self, dataset: str='', q: str='', bbox: str='', prod_formats: str='', max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
