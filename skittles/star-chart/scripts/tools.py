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
from .fetchers import StarChart


def star_chart_search_object( name: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search for an astronomical object.
	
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
	"""
	provider = StarChart( )
	return provider.search_object( name=name, time=time )


def star_chart_fetch_object_chart( name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, image_source: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Construct an interactive object chart and search for the object.
	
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
	"""
	provider = StarChart( )
	return provider.fetch_object_chart( name=name, zoom=zoom, box_color=box_color, show_box=show_box, image_source=image_source, time=time )


def star_chart_fetch_coordinate_chart( ra: float, dec: float, zoom: int=5, box_color: str='yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, image_source: str='' ) -> Dict[ str, Any ] | None:
	"""Construct an interactive coordinate chart URL.
	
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
	"""
	provider = StarChart( )
	return provider.fetch_coordinate_chart( ra=ra, dec=dec, zoom=zoom, box_color=box_color, show_box=show_box, show_grid=show_grid, show_lines=show_lines, show_boundaries=show_boundaries, image_source=image_source )


def star_chart_fetch_static_chart( ra: float, dec: float, zoom: int=5, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, width: int=900, height: int=450, magnitude: float = 7.5 ) -> Dict[ str, Any ] | None:
	"""Construct a static chart image URL.
	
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
	"""
	provider = StarChart( )
	return provider.fetch_static_chart( ra=ra, dec=dec, zoom=zoom, image_source=image_source, show_grid=show_grid, show_lines=show_lines, show_boundaries=show_boundaries, show_const_names=show_const_names, width=width, height=height, magnitude=magnitude )

TOOL_SCHEMAS = [
    {
        "name": "star_chart_search_object",
        "description": "Search for an astronomical object.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nonblank astronomical object name."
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
        "name": "star_chart_fetch_object_chart",
        "description": "Construct an interactive object chart and search for the object.",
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
                "image_source": {
                    "type": "string",
                    "description": "Optional imagery source identifier; omitted from the query when"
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
        "name": "star_chart_fetch_coordinate_chart",
        "description": "Construct an interactive coordinate chart URL.",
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
                "image_source": {
                    "type": "string",
                    "description": "Optional imagery source identifier; omitted from the query when"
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
        "name": "star_chart_fetch_static_chart",
        "description": "Construct a static chart image URL.",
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
                "width": {
                    "type": "integer",
                    "description": "Requested static image width in pixels. Defaults to 900."
                },
                "height": {
                    "type": "integer",
                    "description": "Requested static image height in pixels. Defaults to 450."
                },
                "magnitude": {
                    "type": "number",
                    "description": "Requested stellar magnitude threshold. Defaults to 7.5."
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
	'star_chart_search_object': star_chart_search_object,
	'star_chart_fetch_object_chart': star_chart_fetch_object_chart,
	'star_chart_fetch_coordinate_chart': star_chart_fetch_coordinate_chart,
	'star_chart_fetch_static_chart': star_chart_fetch_static_chart,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'star_chart_search_object', 'star_chart_fetch_object_chart', 'star_chart_fetch_coordinate_chart', 'star_chart_fetch_static_chart' ]
