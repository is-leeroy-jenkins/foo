# star-map — Tool reference

Request interactive sky-map pages by object or coordinates and retrieve snapshot pages containing links to available image formats.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `extract_links.py`

```python
from scripts.extract_links import extract_links
```

```python
extract_links( html: str, base_url: str ) -> Dict[ str, str ]:
```

Extract image-format links from HTML.

Purpose:
   Match anchor elements labeled JPEG, PNG, GIF, BMP, or TIFF, resolve their references
   against the base URL, and retain the last link for each lowercase format.

Args:
   html (str): Snapshot HTML; empty or non-string content returns no links.
   base_url (str): Base URL for relative references.

Returns:
   Dict[str, str]: Image-format labels mapped to resolved URLs.

Raises:
   Exception: Raised when link extraction fails.

### `fetch_object_link.py`

```python
from scripts.fetch_object_link import fetch_object_link
```

```python
fetch_object_link( name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_coordinate_link.py`

```python
from scripts.fetch_coordinate_link import fetch_coordinate_link
```

```python
fetch_coordinate_link( ra: float, dec: float, zoom: int=5, box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.

### `fetch_snapshot.py`

```python
from scripts.fetch_snapshot import fetch_snapshot
```

```python
fetch_snapshot( ra: float, dec: float, zoom: int=10, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when argument validation, provider retrieval, or response processing
       fails.
