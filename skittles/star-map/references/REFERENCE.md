# Star Map — Reference

Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import StarMap

provider = StarMap( )
result = provider.fetch_object_link( name='Vega' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
StarMap( )
```

## Supported operations

### `fetch_object_link`

```python
fetch_object_link( self, name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve an interactive object map page.

Purpose:
   Construct a named-object URL with marker and zoom options, issue a GET request, and
   return metadata and an HTML preview.

Args:
   name (str): Nonblank astronomical object name.
   zoom (int): Map zoom level. Defaults to 5.
   box_color (str): Marker box color. Defaults to 'yellow'.
   show_box (bool): Display the marker box. Defaults to True.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, target, zoom, submitted parameters, interactive URL, HTTP status,
       and first 2000 characters of HTML.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_coordinate_link`

```python
fetch_coordinate_link( self, ra: float, dec: float, zoom: int=5, box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve an interactive coordinate map page.

Purpose:
   Construct a coordinate-centered URL with marker, grid, and constellation options, issue
   a GET request, and return metadata and an HTML preview.

Args:
   ra (float): Right ascension value passed to Sky-Map.
   dec (float): Declination value passed to Sky-Map.
   zoom (int): Map zoom level. Defaults to 5.
   box_color (str): Marker box color. Defaults to 'yellow'.
   show_box (bool): Display the marker box. Defaults to True.
   show_grid (bool): Display the coordinate grid. Defaults to True.
   show_lines (bool): Display constellation lines. Defaults to True.
   show_boundaries (bool): Display constellation boundaries. Defaults to True.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, target, zoom, submitted parameters, interactive URL, HTTP status,
       and first 2000 characters of HTML.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_snapshot`

```python
fetch_snapshot( self, ra: float, dec: float, zoom: int=10, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve snapshot image links.

Purpose:
   Request the coordinate-centered snapshot page, extract image-format links, and prefer
   PNG over JPEG without downloading the linked images.

Args:
   ra (float): Right ascension value passed to Sky-Map.
   dec (float): Declination value passed to Sky-Map.
   zoom (int): Map zoom level. Defaults to 10.
   image_source (str): Sky imagery source identifier. Defaults to 'DSS2'.
   show_grid (bool): Display the coordinate grid. Defaults to True.
   show_lines (bool): Display constellation lines. Defaults to True.
   show_boundaries (bool): Display constellation boundaries. Defaults to True.
   show_const_names (bool): Display constellation names. Defaults to False.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Coordinates, zoom, imagery source, parameters, snapshot page URL, image
       links, preferred image URL, HTTP status, and HTML preview.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
