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
from .fetchers import USGSTheNationalMap


def national_map_fetch_datasets( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve TNMAccess dataset metadata.
	
	Purpose:
	   Request the datasets endpoint, extract records, shape dataset rows, and package the
	   result.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = USGSTheNationalMap( )
	return provider.fetch_datasets( time=time )


def national_map_fetch_products( dataset: str='', q: str='', bbox: str='', prod_formats: str='', max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search TNMAccess products.
	
	Purpose:
	   Validate geographic bounds and pagination, attach optional dataset, search and format
	   filters, retrieve products, and shape metadata rows.
	
	Args:
	   dataset (str): Optional dataset filter. Defaults to an empty string.
	   q (str): Optional search expression. Defaults to an empty string.
	   bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
	       -180 through 180 and latitude within -90 through 90, with strictly increasing
	       bounds. Defaults to an empty string.
	   prod_formats (str): Optional product format filter. Defaults to an empty string.
	   max_items (int): Requested maximum record count from 1 through 500. Defaults to 25.
	   offset (int): Pagination offset from 0 through 10000. Defaults to 0.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = USGSTheNationalMap( )
	return provider.fetch_products( dataset=dataset, q=q, bbox=bbox, prod_formats=prod_formats, max_items=max_items, offset=offset, time=time )

TOOL_SCHEMAS = [
    {
        "name": "national_map_fetch_datasets",
        "description": "Retrieve TNMAccess dataset metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "national_map_fetch_products",
        "description": "Search TNMAccess products.",
        "parameters": {
            "type": "object",
            "properties": {
                "dataset": {
                    "type": "string",
                    "description": "Optional dataset filter. Defaults to an empty string."
                },
                "q": {
                    "type": "string",
                    "description": "Optional search expression. Defaults to an empty string."
                },
                "bbox": {
                    "type": "string",
                    "description": "Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within"
                },
                "prod_formats": {
                    "type": "string",
                    "description": "Optional product format filter. Defaults to an empty string."
                },
                "max_items": {
                    "type": "integer",
                    "description": "Requested maximum record count from 1 through 500. Defaults to 25."
                },
                "offset": {
                    "type": "integer",
                    "description": "Pagination offset from 0 through 10000. Defaults to 0."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'national_map_fetch_datasets': national_map_fetch_datasets,
	'national_map_fetch_products': national_map_fetch_products,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'national_map_fetch_datasets', 'national_map_fetch_products' ]
