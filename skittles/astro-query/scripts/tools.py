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
from .fetchers import AstroQuery


def astro_query_object_search( name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
	"""Retrieve SIMBAD object records.
	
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
	"""
	provider = AstroQuery( )
	return provider.object_search( name=name, row_limit=row_limit )


def astro_query_object_ids( name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
	"""Retrieve alternate SIMBAD identifiers.
	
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
	"""
	provider = AstroQuery( )
	return provider.object_ids( name=name, row_limit=row_limit )


def astro_query_region_search( ra: str, dec: str, radius: float=0.5, radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None:
	"""Retrieve SIMBAD objects in a sky region.
	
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
	"""
	provider = AstroQuery( )
	return provider.region_search( ra=ra, dec=dec, radius=radius, radius_unit=radius_unit, row_limit=row_limit )

TOOL_SCHEMAS = [
    {
        "name": "astro_query_object_search",
        "description": "Retrieve SIMBAD object records.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nonblank object name."
                },
                "row_limit": {
                    "type": "integer",
                    "description": "SIMBAD row limit. Defaults to 100."
                }
            },
            "required": [
                "name"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "astro_query_object_ids",
        "description": "Retrieve alternate SIMBAD identifiers.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nonblank object name."
                },
                "row_limit": {
                    "type": "integer",
                    "description": "SIMBAD row limit. Defaults to 100."
                }
            },
            "required": [
                "name"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "astro_query_region_search",
        "description": "Retrieve SIMBAD objects in a sky region.",
        "parameters": {
            "type": "object",
            "properties": {
                "ra": {
                    "type": "string",
                    "description": "Nonblank right ascension interpreted as hour angle."
                },
                "dec": {
                    "type": "string",
                    "description": "Nonblank declination interpreted in degrees."
                },
                "radius": {
                    "type": "number",
                    "description": "Angular search radius. Defaults to 0.5."
                },
                "radius_unit": {
                    "type": "string",
                    "description": "deg, arcmin, or arcsec. Defaults to 'deg'."
                },
                "row_limit": {
                    "type": "integer",
                    "description": "SIMBAD row limit. Defaults to 100."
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
	'astro_query_object_search': astro_query_object_search,
	'astro_query_object_ids': astro_query_object_ids,
	'astro_query_region_search': astro_query_region_search,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'astro_query_object_search', 'astro_query_object_ids', 'astro_query_region_search' ]
