# Global Imagery — Reference

Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection axis ordering, and retrieve image files with request and output metadata.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `NASA_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GlobalImagery

provider = GlobalImagery( )
result = provider.get_capabilities_url( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GlobalImagery( )
```

## Supported operations

### `get_capabilities_url`

```python
get_capabilities_url( self, projection: str='epsg4326', quality: str='best', version: str='1.1.1' ) -> str:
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
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_wms_map`

```python
fetch_wms_map( self, layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, output_dir: str='python-examples', output_name: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_map_services`

```python
fetch_map_services( self ) -> Dict[ str, Any ] | None:
```

Download the predefined global MODIS image.

Purpose:
   Request the global MODIS Terra true-color image for 2021-09-21 in EPSG:4326 at 1200 by
   600 pixels and save the PNG in python-examples.

Returns:
   Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
       count, layer, date, bounds, and summary.

Raises:
   Error: Raised when input validation, retrieval, or response processing fails.

### `fetch_mercator_map`

```python
fetch_mercator_map( self, ccrs=None ) -> Dict[ str, Any ] | None:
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
   Error: Raised when input validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
