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
from .fetchers import StarMap


def star_map_fetch_object_link( name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an interactive object map page.
	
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
	"""
	provider = StarMap( )
	return provider.fetch_object_link( name=name, zoom=zoom, box_color=box_color, show_box=show_box, time=time )


def star_map_fetch_coordinate_link( ra: float, dec: float, zoom: int=5, box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an interactive coordinate map page.
	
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
	"""
	provider = StarMap( )
	return provider.fetch_coordinate_link( ra=ra, dec=dec, zoom=zoom, box_color=box_color, show_box=show_box, show_grid=show_grid, show_lines=show_lines, show_boundaries=show_boundaries, time=time )


def star_map_fetch_snapshot( ra: float, dec: float, zoom: int=10, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve snapshot image links.
	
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
	"""
	provider = StarMap( )
	return provider.fetch_snapshot( ra=ra, dec=dec, zoom=zoom, image_source=image_source, show_grid=show_grid, show_lines=show_lines, show_boundaries=show_boundaries, show_const_names=show_const_names, time=time )

TOOL_SCHEMAS = [
    {
        "name": "star_map_fetch_object_link",
        "description": "Retrieve an interactive object map page.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nonblank astronomical object name."
                },
                "zoom": {
                    "type": "integer",
                    "description": "Map zoom level. Defaults to 5."
                },
                "box_color": {
                    "type": "string",
                    "description": "Marker box color. Defaults to 'yellow'."
                },
                "show_box": {
                    "type": "boolean",
                    "description": "Display the marker box. Defaults to True."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "name"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "star_map_fetch_coordinate_link",
        "description": "Retrieve an interactive coordinate map page.",
        "parameters": {
            "type": "object",
            "properties": {
                "ra": {
                    "type": "number",
                    "description": "Right ascension value passed to Sky-Map."
                },
                "dec": {
                    "type": "number",
                    "description": "Declination value passed to Sky-Map."
                },
                "zoom": {
                    "type": "integer",
                    "description": "Map zoom level. Defaults to 5."
                },
                "box_color": {
                    "type": "string",
                    "description": "Marker box color. Defaults to 'yellow'."
                },
                "show_box": {
                    "type": "boolean",
                    "description": "Display the marker box. Defaults to True."
                },
                "show_grid": {
                    "type": "boolean",
                    "description": "Display the coordinate grid. Defaults to True."
                },
                "show_lines": {
                    "type": "boolean",
                    "description": "Display constellation lines. Defaults to True."
                },
                "show_boundaries": {
                    "type": "boolean",
                    "description": "Display constellation boundaries. Defaults to True."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "ra",
                "dec"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "star_map_fetch_snapshot",
        "description": "Retrieve snapshot image links.",
        "parameters": {
            "type": "object",
            "properties": {
                "ra": {
                    "type": "number",
                    "description": "Right ascension value passed to Sky-Map."
                },
                "dec": {
                    "type": "number",
                    "description": "Declination value passed to Sky-Map."
                },
                "zoom": {
                    "type": "integer",
                    "description": "Map zoom level. Defaults to 10."
                },
                "image_source": {
                    "type": "string",
                    "description": "Sky imagery source identifier. Defaults to 'DSS2'."
                },
                "show_grid": {
                    "type": "boolean",
                    "description": "Display the coordinate grid. Defaults to True."
                },
                "show_lines": {
                    "type": "boolean",
                    "description": "Display constellation lines. Defaults to True."
                },
                "show_boundaries": {
                    "type": "boolean",
                    "description": "Display constellation boundaries. Defaults to True."
                },
                "show_const_names": {
                    "type": "boolean",
                    "description": "Display constellation names. Defaults to False."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "ra",
                "dec"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'star_map_fetch_object_link': star_map_fetch_object_link,
	'star_map_fetch_coordinate_link': star_map_fetch_coordinate_link,
	'star_map_fetch_snapshot': star_map_fetch_snapshot,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'star_map_fetch_object_link', 'star_map_fetch_coordinate_link', 'star_map_fetch_snapshot' ]
