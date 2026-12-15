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
from .fetchers import UvIndex


def uv_index_fetch_daily_zip( zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve daily UV forecasts by ZIP code.
	
	Purpose:
	   Validate the location, encode its values as URL path segments, request the EPA daily
	   endpoint, and shape and summarize the returned records.
	
	Args:
	   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UvIndex( )
	return provider.fetch_daily_zip( zip_code=zip_code, time=time )


def uv_index_fetch_daily_city_state( city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve daily UV forecasts by city and state.
	
	Purpose:
	   Validate the location, encode its values as URL path segments, request the EPA daily
	   endpoint, and shape and summarize the returned records.
	
	Args:
	   city (str): Nonblank city name without forward or backward path separators.
	   state (str): Two-letter alphabetic state code after trimming and uppercasing.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UvIndex( )
	return provider.fetch_daily_city_state( city=city, state=state, time=time )


def uv_index_fetch_hourly_zip( zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve hourly UV forecasts by ZIP code.
	
	Purpose:
	   Validate the location, encode its values as URL path segments, request the EPA hourly
	   endpoint, and shape and summarize the returned records.
	
	Args:
	   zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UvIndex( )
	return provider.fetch_hourly_zip( zip_code=zip_code, time=time )


def uv_index_fetch_hourly_city_state( city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve hourly UV forecasts by city and state.
	
	Purpose:
	   Validate the location, encode its values as URL path segments, request the EPA hourly
	   endpoint, and shape and summarize the returned records.
	
	Args:
	   city (str): Nonblank city name without forward or backward path separators.
	   state (str): Two-letter alphabetic state code after trimming and uppercasing.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UvIndex( )
	return provider.fetch_hourly_city_state( city=city, state=state, time=time )

TOOL_SCHEMAS = [
    {
        "name": "uv_index_fetch_daily_zip",
        "description": "Retrieve daily UV forecasts by ZIP code.",
        "parameters": {
            "type": "object",
            "properties": {
                "zip_code": {
                    "type": "string",
                    "description": "Five-digit ZIP or ZIP+4 string after trimming."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "zip_code"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "uv_index_fetch_daily_city_state",
        "description": "Retrieve daily UV forecasts by city and state.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Nonblank city name without forward or backward path separators."
                },
                "state": {
                    "type": "string",
                    "description": "Two-letter alphabetic state code after trimming and uppercasing."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "city",
                "state"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "uv_index_fetch_hourly_zip",
        "description": "Retrieve hourly UV forecasts by ZIP code.",
        "parameters": {
            "type": "object",
            "properties": {
                "zip_code": {
                    "type": "string",
                    "description": "Five-digit ZIP or ZIP+4 string after trimming."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "zip_code"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "uv_index_fetch_hourly_city_state",
        "description": "Retrieve hourly UV forecasts by city and state.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Nonblank city name without forward or backward path separators."
                },
                "state": {
                    "type": "string",
                    "description": "Two-letter alphabetic state code after trimming and uppercasing."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "city",
                "state"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'uv_index_fetch_daily_zip': uv_index_fetch_daily_zip,
	'uv_index_fetch_daily_city_state': uv_index_fetch_daily_city_state,
	'uv_index_fetch_hourly_zip': uv_index_fetch_hourly_zip,
	'uv_index_fetch_hourly_city_state': uv_index_fetch_hourly_city_state,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'uv_index_fetch_daily_zip', 'uv_index_fetch_daily_city_state', 'uv_index_fetch_hourly_zip', 'uv_index_fetch_hourly_city_state' ]
