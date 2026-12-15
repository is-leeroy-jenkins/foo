# astro-catalog — Tool reference

Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy tables into row dictionaries, and optionally retain CSV or TSV representations.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `normalize_attribute_path.py`

```python
from scripts.normalize_attribute_path import normalize_attribute_path
```

```python
normalize_attribute_path( quantity: str='', attributes: str='' ) -> str:
```

Assemble a legacy attribute path.

Purpose:
   Strip nonblank quantity and comma-separated attribute components and join them with
   slashes.

Args:
   quantity (str): Optional quantity path component. Defaults to an empty string.
   attributes (str): Optional comma-separated attribute components. Defaults to an empty
       string.

Returns:
   str: Slash-separated path, or an empty string when no components are supplied.

### `parse_argument.py`

```python
from scripts.parse_argument import parse_argument
```

```python
parse_argument( argument_string: str ) -> Dict[ str, Any ]:
```

Parse provider argument text.

Purpose:
   Split text on commas and newlines, trim tokens, split each key/value pair on its first
   equals sign, and use an empty value for bare keys.

Args:
   argument_string (str): Provider option text; blank text returns an empty dictionary.

Returns:
   Dict[str, Any]: Parsed option names mapped to string values.

### `serialize_table.py`

```python
from scripts.serialize_table import serialize_table
```

```python
serialize_table( table: Table, catalog: str ) -> Dict[ str, Any ]:
```

Serialize an Astropy catalog table.

Purpose:
   Convert table rows to dictionaries, replace masked cells with None, unwrap NumPy
   scalars, decode bytes as UTF-8, and stringify other unsupported cell values.

Args:
   table (Table): Astropy table to serialize.
   catalog (str): Nonblank catalog label.

Returns:
   Dict[str, Any]: Catalog label, column names, serialized rows, and row count.

Raises:
   Exception: Raised when validation or table serialization fails.

### `fetch_object.py`

```python
from scripts.fetch_object import fetch_object
```

```python
fetch_object( name: str, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `cone_search.py`

```python
from scripts.cone_search import cone_search
```

```python
cone_search( ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
