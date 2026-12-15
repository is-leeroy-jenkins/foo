# astro-query — Tool reference

Use Astroquery Simbad to retrieve object records, alternate identifiers, and sky regions, converting returned Astropy table cells to strings.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `table_to_records.py`

```python
from scripts.table_to_records import table_to_records
```

```python
table_to_records( table: Table | None ) -> List[ Dict[ str, Any ] ]:
```

Convert an Astropy table to text records.

Purpose:
   Convert each cell to a string, substituting an empty string for individual conversion
   failures; return no records for None.

Args:
   table (Table | None): Astropy table or None.

Returns:
   List[Dict[str, Any]]: Row dictionaries containing string values.

Raises:
   Exception: Raised when table-level conversion fails.

### `object_search.py`

```python
from scripts.object_search import object_search
```

```python
object_search( name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
```

Retrieve SIMBAD object records.

Purpose:
   Set the SIMBAD row limit, query the named object, and convert the result table to text
   records.

Args:
   name (str): Nonblank object name.
   row_limit (int): SIMBAD row limit. Defaults to 100.

Returns:
   Dict[str, Any]: Mode, object query, row limit, column names, and string-valued row
       dictionaries; empty columns and rows if no table is returned.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `object_ids.py`

```python
from scripts.object_ids import object_ids
```

```python
object_ids( name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
```

Retrieve alternate SIMBAD identifiers.

Purpose:
   Set the SIMBAD row limit, query identifiers for the named object, and convert the result
   table to text records.

Args:
   name (str): Nonblank object name.
   row_limit (int): SIMBAD row limit. Defaults to 100.

Returns:
   Dict[str, Any]: Mode, object query, row limit, column names, and string-valued row
       dictionaries; empty columns and rows if no table is returned.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `region_search.py`

```python
from scripts.region_search import region_search
```

```python
region_search( ra: str, dec: str, radius: float=0.5, radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None:
```

Retrieve SIMBAD objects in a sky region.

Purpose:
   Construct a SkyCoord with hour-angle right ascension and degree declination, resolve the
   radius unit, and query SIMBAD around the coordinate.

Args:
   ra (str): Nonblank right ascension interpreted as hour angle.
   dec (str): Nonblank declination interpreted in degrees.
   radius (float): Angular search radius. Defaults to 0.5.
   radius_unit (str): deg, arcmin, or arcsec. Defaults to 'deg'.
   row_limit (int): SIMBAD row limit. Defaults to 100.

Returns:
   Dict[str, Any]: Mode, coordinate values, radius, radius unit, row limit, column names,
       and string-valued rows.

Raises:
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
