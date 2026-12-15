'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                tools.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="tools.py" company="Terry D. Eppler">

	     tools.py
	     Copyright ©  2025 Terry Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use,
     copy, modify, merge, publish, distribute, sublicense,
     and/or sell copies of the Software,
     and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT.
     IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
     DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
     DEALINGS IN THE SOFTWARE.

     You can contact me at:  terryeppler@gmail.com or eppler.terry@epa.gov

  </copyright>
  <summary>
    tools.py
  </summary>
  ******************************************************************************************
  '''

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from .fetchers import GlobalImagery


def global_imagery_get_capabilities_url( projection: str='epsg4326', quality: str='best', version: str='1.1.1' ) -> str:
	"""Build a WMS capabilities URL.
	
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
	"""
	provider = GlobalImagery( )
	return provider.get_capabilities_url( projection=projection, quality=quality, version=version )


def global_imagery_fetch_wms_map( layer: str, image_date: str, bbox: List[ float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, output_dir: str='python-examples', output_name: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Download a GIBS map image.
	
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
	"""
	provider = GlobalImagery( )
	return provider.fetch_wms_map( layer=layer, image_date=image_date, bbox=tuple( bbox ), width=width, height=height, projection=projection, quality=quality, image_format=image_format, transparent=transparent, output_dir=output_dir, output_name=output_name, time=time )


def global_imagery_fetch_map_services( ) -> Dict[ str, Any ] | None:
	"""Download the predefined global MODIS image.
	
	Purpose:
	   Request the global MODIS Terra true-color image for 2021-09-21 in EPSG:4326 at 1200 by
	   600 pixels and save the PNG in python-examples.
	
	Returns:
	   Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
	       count, layer, date, bounds, and summary.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = GlobalImagery( )
	return provider.fetch_map_services( )


def global_imagery_fetch_mercator_map( ccrs=None ) -> Dict[ str, Any ] | None:
	"""Download the predefined Mercator Landsat image.
	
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
	"""
	provider = GlobalImagery( )
	return provider.fetch_mercator_map( ccrs=ccrs )

TOOL_SCHEMAS = [
    {
        "name": "global_imagery_get_capabilities_url",
        "description": "Build a WMS capabilities URL.",
        "parameters": {
            "type": "object",
            "properties": {
                "projection": {
                    "type": "string",
                    "description": "epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are"
                },
                "quality": {
                    "type": "string",
                    "description": "Nonblank service quality identifier containing lowercase letters, digits,"
                },
                "version": {
                    "type": "string",
                    "description": "WMS version 1.1.1 or 1.3.0. Defaults to '1.1.1'."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "global_imagery_fetch_wms_map",
        "description": "Download a GIBS map image.",
        "parameters": {
            "type": "object",
            "properties": {
                "layer": {
                    "type": "string",
                    "description": "Nonblank WMS layer identifier using letters, digits, underscores, commas,"
                },
                "image_date": {
                    "type": "string",
                    "description": "Nonblank imagery time value passed to the WMS TIME parameter."
                },
                "bbox": {
                    "type": "array",
                    "items": {
                        "type": "number"
                    },
                    "minItems": 4,
                    "maxItems": 4,
                    "description": "Finite west, south, east, north bounds in the"
                },
                "width": {
                    "type": "integer",
                    "description": "Positive image width in pixels. Defaults to 1200."
                },
                "height": {
                    "type": "integer",
                    "description": "Positive image height in pixels. Defaults to 600."
                },
                "projection": {
                    "type": "string",
                    "description": "epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are"
                },
                "quality": {
                    "type": "string",
                    "description": "Nonblank service quality identifier containing lowercase letters, digits,"
                },
                "image_format": {
                    "type": "string",
                    "description": "image/png or image/jpeg. Defaults to 'image/png'."
                },
                "transparent": {
                    "type": "boolean",
                    "description": "Request a transparent background. Defaults to True."
                },
                "output_dir": {
                    "type": "string",
                    "description": "Destination directory. Defaults to 'python-examples'; a blank value"
                },
                "output_name": {
                    "type": "string",
                    "description": "Destination filename. Defaults to an empty string, generating a"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "layer",
                "image_date",
                "bbox"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "global_imagery_fetch_map_services",
        "description": "Download the predefined global MODIS image.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "global_imagery_fetch_mercator_map",
        "description": "Download the predefined Mercator Landsat image.",
        "parameters": {
            "type": "object",
            "properties": {
                "ccrs": {
                    "type": "null",
                    "description": "Reserved compatibility argument; unused. Defaults to None."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'global_imagery_get_capabilities_url': global_imagery_get_capabilities_url,
	'global_imagery_fetch_wms_map': global_imagery_fetch_wms_map,
	'global_imagery_fetch_map_services': global_imagery_fetch_map_services,
	'global_imagery_fetch_mercator_map': global_imagery_fetch_mercator_map,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'global_imagery_get_capabilities_url', 'global_imagery_fetch_wms_map', 'global_imagery_fetch_map_services', 'global_imagery_fetch_mercator_map' ]
