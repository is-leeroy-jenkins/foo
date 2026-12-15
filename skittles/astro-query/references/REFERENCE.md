# Astro Query — Reference

Use Astroquery Simbad to retrieve object records, alternate identifiers, and sky regions, converting returned Astropy table cells to strings.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import AstroQuery

provider = AstroQuery( )
result = provider.object_search( name='Vega' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
AstroQuery( )
```

## Supported operations

### `object_search`

```python
object_search( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `object_ids`

```python
object_ids( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `region_search`

```python
region_search( self, ra: str, dec: str, radius: float=0.5, radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
