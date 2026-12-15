# Usgs Science Base — Reference

Search ScienceBase items or retrieve a single item, validate catalog paths and pagination, and package shaped metadata and raw records.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import USGSScienceBase

provider = USGSScienceBase( )
result = provider.fetch_items( q='geology', max_items=5 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
USGSScienceBase( )
```

## Supported operations

### `fetch_items`

```python
fetch_items( self, q: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Search ScienceBase catalog items.

Purpose:
   Validate pagination, request JSON with optional query and fields, extract records, and
   package shaped item rows.

Args:
   q (str): Optional search expression. Defaults to an empty string.
   max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
       Defaults to 25.
   offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
       0.
   fields (str): Optional provider field-selection expression. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_item`

```python
fetch_item( self, item_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a single ScienceBase catalog item.

Purpose:
   Require an item identifier, request its catalog path, shape the decoded item, and
   package one row.

Args:
   item_id (str): Nonblank ScienceBase item identifier.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
