# Astro Catalog — Reference

Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import AstroCatalog

provider = AstroCatalog( )
result = provider.fetch_object( name='Vega' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
AstroCatalog( )
```

## Supported operations

### `fetch_object`

```python
fetch_object( self, name: str, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
```

Query an astronomical object by name.

Purpose:
   Encode the object name, reject unsupported legacy quantity and attribute paths, parse
   provider options, and delegate to request.

Args:
   name (str): Nonblank astronomical object name or identifier.
   quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
       string.
   attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
       rejected. Defaults to an empty string.
   arguments (str): Comma- or newline-separated provider options, such as provider,
       catalog, and row_limit. Defaults to an empty string.
   data_format (str): json, csv, or tsv. Defaults to 'json'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
       and formatted_tables for CSV or TSV output.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `cone_search`

```python
cone_search( self, ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
```

Query an astronomical coordinate cone.

Purpose:
   Validate coordinates, radius and format, reject unsupported legacy paths, and delegate
   to request using the catalog route.

Args:
   ra (str): Nonblank right ascension interpreted in degrees.
   dec (str): Nonblank declination interpreted in degrees.
   radius (int): Positive cone radius in arcminutes. Defaults to 2.
   quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
       string.
   attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
       rejected. Defaults to an empty string.
   arguments (str): Comma- or newline-separated provider options, such as provider,
       catalog, and row_limit. Defaults to an empty string.
   data_format (str): json, csv, or tsv. Defaults to 'json'.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
       and formatted_tables for CSV or TSV output.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
