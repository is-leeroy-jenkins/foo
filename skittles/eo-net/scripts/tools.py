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
from .fetchers import EoNet


def eo_net_fetch_events( source: str='', category: str='', status: str='open', limit: int=25, days: int=30, start_date: str='', end_date: str='', bbox: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve EONET natural events.
	
	Purpose:
	   Validate status, integer limit and lookback, optional date pair and bounding box, submit
	   event filters including days even when explicit dates are supplied, and package shaped
	   events.
	
	Args:
	   source (str): Optional event source filter. Defaults to an empty string.
	   category (str): Optional event category filter. Defaults to an empty string.
	   status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
	       'open'.
	   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	       25.
	   days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
	       to 30.
	   start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
	       Defaults to an empty string.
	   end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
	       Defaults to an empty string.
	   bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
	       longitude within -180 through 180 and latitude within -90 through 90, with strictly
	       increasing west-to-east and south-to-north bounds. Defaults to an empty string.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = EoNet( )
	return provider.fetch_events( source=source, category=category, status=status, limit=limit, days=days, start_date=start_date, end_date=end_date, bbox=bbox, time=time )


def eo_net_fetch_categories( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve EONET event categories.
	
	Purpose:
	   Request the categories endpoint without filters and package shaped category metadata.
	
	Args:
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = EoNet( )
	return provider.fetch_categories( time=time )

TOOL_SCHEMAS = [
    {
        "name": "eo_net_fetch_events",
        "description": "Retrieve EONET natural events.",
        "parameters": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "Optional event source filter. Defaults to an empty string."
                },
                "category": {
                    "type": "string",
                    "description": "Optional event category filter. Defaults to an empty string."
                },
                "status": {
                    "type": "string",
                    "description": "open, closed, or all; trimmed and converted to lowercase. Defaults to"
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer record limit from 1 through 500; booleans are rejected. Defaults to"
                },
                "days": {
                    "type": "integer",
                    "description": "Integer lookback period from 1 through 3650; booleans are rejected. Defaults"
                },
                "start_date": {
                    "type": "string",
                    "description": "Optional start date parsed with YYYY-MM-DD; supply with end_date."
                },
                "end_date": {
                    "type": "string",
                    "description": "Optional end date parsed with YYYY-MM-DD, on or after start_date."
                },
                "bbox": {
                    "type": "string",
                    "description": "Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "eo_net_fetch_categories",
        "description": "Retrieve EONET event categories.",
        "parameters": {
            "type": "object",
            "properties": {
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'eo_net_fetch_events': eo_net_fetch_events,
	'eo_net_fetch_categories': eo_net_fetch_categories,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'eo_net_fetch_events', 'eo_net_fetch_categories' ]
