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
from .fetchers import USGSScienceBase


def usgs_science_base_fetch_items( q: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search ScienceBase catalog items.
	
	Purpose:
	   Validate pagination, request JSON with optional query and fields, extract records, and
	   package shaped item rows.
	
	Args:
	   q (str): Optional search expression. Defaults to an empty string.
	   max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
	       Defaults to 25.
	   offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
	       0.
	   fields (str): Optional provider field-selection expression. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = USGSScienceBase( )
	return provider.fetch_items( q=q, max_items=max_items, offset=offset, fields=fields, time=time )


def usgs_science_base_fetch_item( item_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a single ScienceBase catalog item.
	
	Purpose:
	   Require an item identifier, request its catalog path, shape the decoded item, and
	   package one row.
	
	Args:
	   item_id (str): Nonblank ScienceBase item identifier.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = USGSScienceBase( )
	return provider.fetch_item( item_id=item_id, time=time )

TOOL_SCHEMAS = [
    {
        "name": "usgs_science_base_fetch_items",
        "description": "Search ScienceBase catalog items.",
        "parameters": {
            "type": "object",
            "properties": {
                "q": {
                    "type": "string",
                    "description": "Optional search expression. Defaults to an empty string."
                },
                "max_items": {
                    "type": "integer",
                    "description": "Requested maximum record count, a multiple of five from 5 through 1000."
                },
                "offset": {
                    "type": "integer",
                    "description": "Pagination offset, a multiple of five from 0 through 150000. Defaults to"
                },
                "fields": {
                    "type": "string",
                    "description": "Optional provider field-selection expression. Defaults to an empty string."
                },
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
        "name": "usgs_science_base_fetch_item",
        "description": "Retrieve a single ScienceBase catalog item.",
        "parameters": {
            "type": "object",
            "properties": {
                "item_id": {
                    "type": "string",
                    "description": "Nonblank ScienceBase item identifier."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "item_id"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'usgs_science_base_fetch_items': usgs_science_base_fetch_items,
	'usgs_science_base_fetch_item': usgs_science_base_fetch_item,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'usgs_science_base_fetch_items', 'usgs_science_base_fetch_item' ]
