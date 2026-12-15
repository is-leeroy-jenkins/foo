# global-imagery — Tool reference

Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `NASA_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `get_capabilities_url.py`

```python
from scripts.get_capabilities_url import get_capabilities_url
```

```python
get_capabilities_url( projection: str='epsg4326', quality: str='best', version: str='1.1.1' ) -> str:
```

Build a WMS capabilities URL.

Purpose:
   Validate projection, quality and version, then assemble the GetCapabilities query
   without issuing a request.

Args:
   projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
       normalized. Defaults to 'epsg4326'.
   quality (str): Nonblank service quality identifier containing lowercase letters, digits,
       underscores, or hyphens. Defaults to 'best'.
   version (str): WMS version 1.1.1 or 1.3.0. Defaults to '1.1.1'.

Returns:
   str: Complete URL for the GetCapabilities operation.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `build_wms_url.py`

```python
from scripts.build_wms_url import build_wms_url
```

```python
build_wms_url( layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, version: str='1.1.1' ) -> str:
```

Build a WMS map URL.

Purpose:
   Validate bounds, dimensions, projection, layer, format and transparency; use CRS and
   latitude-first EPSG:4326 bounds for WMS 1.3.0, otherwise the applicable SRS or CRS
   ordering.

Args:
   layer (str): Nonblank WMS layer identifier using letters, digits, underscores, commas,
       or hyphens.
   image_date (str): Nonblank imagery time value passed to the WMS TIME parameter.
   bbox (Tuple[float, float, float, float]): Finite west, south, east, north bounds in the
       selected projection, with increasing axes.
   width (int): Positive image width in pixels. Defaults to 1200.
   height (int): Positive image height in pixels. Defaults to 600.
   projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
       normalized. Defaults to 'epsg4326'.
   quality (str): Nonblank service quality identifier containing lowercase letters, digits,
       underscores, or hyphens. Defaults to 'best'.
   image_format (str): image/png or image/jpeg. Defaults to 'image/png'.
   transparent (bool): Request a transparent background. Defaults to True.
   version (str): WMS version 1.1.1 or 1.3.0. Defaults to '1.1.1'.

Returns:
   str: Complete URL for the GetMap operation.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_wms_map.py`

```python
from scripts.fetch_wms_map import fetch_wms_map
```

```python
fetch_wms_map( layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, output_dir: str='python-examples', output_name: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Download a GIBS map image.

Purpose:
   Construct a GetMap URL using the builder's default WMS version, create the output
   directory, request the image, require an image content type, and write the response
   bytes to disk.

Args:
   layer (str): Nonblank WMS layer identifier using letters, digits, underscores, commas,
       or hyphens.
   image_date (str): Nonblank imagery time value passed to the WMS TIME parameter.
   bbox (Tuple[float, float, float, float]): Finite west, south, east, north bounds in the
       selected projection, with increasing axes.
   width (int): Positive image width in pixels. Defaults to 1200.
   height (int): Positive image height in pixels. Defaults to 600.
   projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
       normalized. Defaults to 'epsg4326'.
   quality (str): Nonblank service quality identifier containing lowercase letters, digits,
       underscores, or hyphens. Defaults to 'best'.
   image_format (str): image/png or image/jpeg. Defaults to 'image/png'.
   transparent (bool): Request a transparent background. Defaults to True.
   output_dir (str): Destination directory. Defaults to 'python-examples'; a blank value
       uses the same directory.
   output_name (str): Destination filename. Defaults to an empty string, generating a
       layer-and-date filename.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
       count, layer, date, bounds, and summary.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_map_services.py`

```python
from scripts.fetch_map_services import fetch_map_services
```

```python
fetch_map_services( ) -> Dict[ str, Any ] | None:
```

Download the predefined global MODIS image.

Purpose:
   Request the global MODIS Terra true-color image for 2021-09-21 in EPSG:4326 at 1200 by
   600 pixels and save the PNG in python-examples.

Returns:
   Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
       count, layer, date, bounds, and summary.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_mercator_map.py`

```python
from scripts.fetch_mercator_map import fetch_mercator_map
```

```python
fetch_mercator_map( ccrs=None ) -> Dict[ str, Any ] | None:
```

Download the predefined Mercator Landsat image.

Purpose:
   Request the Landsat WELD annual reflectance image for 2000-12-01 in EPSG:3857 at 600 by
   600 pixels and save the PNG in python-examples.

Args:
   ccrs (Any): Reserved compatibility argument; unused. Defaults to None.

Returns:
   Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
       count, layer, date, bounds, and summary.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.
