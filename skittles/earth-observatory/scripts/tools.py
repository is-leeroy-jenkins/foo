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
from .fetchers import EarthObservatory


def earth_observatory_fetch_events( status: str='open', category: str='', source: str='', limit: int=20, days: int=30, start_date: str='', end_date: str='', time: int=20 ) -> Dict[ str, Any ]:
	"""Retrieve natural events.
	
	Purpose:
	   Validate status, positive limits and paired dates; request events using an explicit date
	   range when present, otherwise use the lookback period.
	
	Args:
	   status (str): Event status: open, closed, or all. Defaults to 'open'.
	   category (str): Optional category filter. Defaults to an empty string.
	   source (str): Optional source filter. Defaults to an empty string.
	   limit (int): Positive requested event count. Defaults to 20.
	   days (int): Positive lookback in days when no explicit dates are supplied. Defaults to
	       30.
	   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
	       empty string.
	   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
	       empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, events collection, title, and description.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = EarthObservatory( )
	return provider.fetch_events( status=status, category=category, source=source, limit=limit, days=days, start_date=start_date, end_date=end_date, time=time )


def earth_observatory_fetch_categories( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve event categories.
	
	Purpose:
	   Request the categories endpoint and validate that the returned category collection is a
	   list.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, categories collection, title, and description.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = EarthObservatory( )
	return provider.fetch_categories( time=time )


def earth_observatory_fetch_sources( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve event sources.
	
	Purpose:
	   Request the sources endpoint and validate that the returned source collection is a list.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, sources collection, title, and description.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = EarthObservatory( )
	return provider.fetch_sources( time=time )


def earth_observatory_fetch_layers( category: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve imagery-layer metadata.
	
	Purpose:
	   Optionally validate a category identifier, request the layers endpoint, and flatten
	   nested category layer lists or use the top-level layers list.
	
	Args:
	   category (str): Optional category identifier containing letters, digits, underscores, or
	       hyphens. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, category, flattened layer list, title, and
	       description.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = EarthObservatory( )
	return provider.fetch_layers( category=category, time=time )

TOOL_SCHEMAS = [
    {
        "name": "earth_observatory_fetch_events",
        "description": "Retrieve natural events.",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": "Event status: open, closed, or all. Defaults to 'open'."
                },
                "category": {
                    "type": "string",
                    "description": "Optional category filter. Defaults to an empty string."
                },
                "source": {
                    "type": "string",
                    "description": "Optional source filter. Defaults to an empty string."
                },
                "limit": {
                    "type": "integer",
                    "description": "Positive requested event count. Defaults to 20."
                },
                "days": {
                    "type": "integer",
                    "description": "Positive lookback in days when no explicit dates are supplied. Defaults to"
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an"
                },
                "end_date": {
                    "type": "string",
                    "description": "End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an"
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
        "name": "earth_observatory_fetch_categories",
        "description": "Retrieve event categories.",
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
        "name": "earth_observatory_fetch_sources",
        "description": "Retrieve event sources.",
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
        "name": "earth_observatory_fetch_layers",
        "description": "Retrieve imagery-layer metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "Optional category identifier containing letters, digits, underscores, or"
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
	'earth_observatory_fetch_events': earth_observatory_fetch_events,
	'earth_observatory_fetch_categories': earth_observatory_fetch_categories,
	'earth_observatory_fetch_sources': earth_observatory_fetch_sources,
	'earth_observatory_fetch_layers': earth_observatory_fetch_layers,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'earth_observatory_fetch_events', 'earth_observatory_fetch_categories', 'earth_observatory_fetch_sources', 'earth_observatory_fetch_layers' ]
