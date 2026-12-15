# Star Chart — Reference

Resolve named astronomical objects through the XML search endpoint and construct interactive or static chart URLs with configurable imagery and overlays.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import StarChart

provider = StarChart( )
result = provider.search_object( name='Vega' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
StarChart( )
```

## Supported operations

### `search_object`

```python
search_object( self, name: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Search for an astronomical object.

Purpose:
   Request the XML search endpoint, parse status and star metadata, and retain returned
   coordinates when a star element exists.

Args:
   name (str): Nonblank astronomical object name.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Search mode, endpoint, parameters, status, verbiage, and object metadata
       or an empty data dictionary.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_object_chart`

```python
fetch_object_chart( self, name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, image_source: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Construct an interactive object chart and search for the object.

Purpose:
   Prepare the chart URL without fetching the chart page, then execute the XML object
   search. The search updates instance URL and parameters before packaging the result.

Args:
   name (str): Nonblank astronomical object name.
   zoom (int): Map zoom level. Defaults to 5.
   box_color (str): Marker box color. Defaults to 'yellow'.
   show_box (bool): Display the marker box. Defaults to True.
   image_source (str): Optional imagery source identifier; omitted from the query when
       blank. Defaults to an empty string.
   time (int): Request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, latest search URL and parameters, prepared chart URL, and object
       search result.

Raises:
   Error: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_coordinate_chart`

```python
fetch_coordinate_chart( self, ra: float, dec: float, zoom: int=5, box_color: str='yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, image_source: str='' ) -> Dict[ str, Any ] | None:
```

Construct an interactive coordinate chart URL.

Purpose:
   Prepare a coordinate chart URL with marker and overlay settings; grid, line and boundary
   flags use inverted numeric encoding. No HTTP request is issued.

Args:
   ra (float): Right ascension value passed to Sky-Map.
   dec (float): Declination value passed to Sky-Map.
   zoom (int): Map zoom level. Defaults to 5.
   box_color (str): Marker box color. Defaults to 'yellow'.
   show_box (bool): Display the marker box. Defaults to True.
   show_grid (bool): Display the coordinate grid. Defaults to True.
   show_lines (bool): Display constellation lines. Defaults to True.
   show_boundaries (bool): Display constellation boundaries. Defaults to True.
   image_source (str): Optional imagery source identifier; omitted from the query when
       blank. Defaults to an empty string.

Returns:
   Dict[str, Any]: Mode, base URL, chart parameters, and prepared interactive chart URL.

Raises:
   Error: Raised when validation or URL construction fails.

### `fetch_static_chart`

```python
fetch_static_chart( self, ra: float, dec: float, zoom: int=5, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, width: int=900, height: int=450, magnitude: float = 7.5 ) -> Dict[ str, Any ] | None:
```

Construct a static chart image URL.

Purpose:
   Prepare a static image URL with coordinates, dimensions, magnitude threshold, imagery
   source, and overlays without downloading the image.

Args:
   ra (float): Right ascension value passed to Sky-Map.
   dec (float): Declination value passed to Sky-Map.
   zoom (int): Map zoom level. Defaults to 5.
   image_source (str): Sky imagery source identifier. Defaults to 'DSS2'.
   show_grid (bool): Display the coordinate grid. Defaults to True.
   show_lines (bool): Display constellation lines. Defaults to True.
   show_boundaries (bool): Display constellation boundaries. Defaults to True.
   show_const_names (bool): Display constellation names. Defaults to False.
   width (int): Requested static image width in pixels. Defaults to 900.
   height (int): Requested static image height in pixels. Defaults to 450.
   magnitude (float): Requested stellar magnitude threshold. Defaults to 7.5.

Returns:
   Dict[str, Any]: Mode, endpoint URL, image parameters, and prepared image URL.

Raises:
   Error: Raised when validation or URL construction fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
