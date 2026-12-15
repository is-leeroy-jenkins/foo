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
from .fetchers import SpaceWeather


def space_weather_fetch_endpoint( endpoint: str, start_date: str, end_date: str, time: int=20, location: str='', catalog: str='', notification_type: str='', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
	"""Retrieve a DONKI endpoint response.
	
	Purpose:
	   Validate the endpoint and paired date interval, add applicable IPS, CMEAnalysis, or
	   notification filters, request JSON, check provider errors, and exclude the API key from
	   returned parameters.
	
	Args:
	   endpoint (str): CME, CMEAnalysis, GST, IPS, FLR, SEP, MPC, RBE, HSS,
	       WSAEnlilSimulations, or notifications.
	   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date.
	   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	   location (str): Optional IPS location filter. Defaults to an empty string.
	   catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to an empty string.
	   notification_type (str): Optional notifications type filter. Defaults to an empty
	       string.
	   most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
	       True.
	   complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
	   speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
	   half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
	       0.
	   keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
	       array or object.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = SpaceWeather( )
	return provider.fetch_endpoint( endpoint=endpoint, start_date=start_date, end_date=end_date, time=time, location=location, catalog=catalog, notification_type=notification_type, most_accurate_only=most_accurate_only, complete_entry_only=complete_entry_only, speed=speed, half_angle=half_angle, keyword=keyword )


def space_weather_fetch( mode: str='cme', start_date: str='', end_date: str='', time: int=20, location: str='ALL', catalog: str='ALL', notification_type: str='all', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
	"""Dispatch a DONKI retrieval operation.
	
	Purpose:
	   Map the selected operation to its provider endpoint and delegate with date and
	   endpoint-specific filters.
	
	Args:
	   mode (str): cme, cme_analysis, gst, ips, flr, sep, mpc, rbe, hss, wsa_enlil, or
	       notifications. Defaults to 'cme'.
	   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
	       empty string; omit both for provider defaults.
	   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
	       empty string; omit both for provider defaults.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	   location (str): Optional IPS location filter. Defaults to 'ALL'.
	   catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to 'ALL'.
	   notification_type (str): Optional notifications type filter. Defaults to 'all'.
	   most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
	       True.
	   complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
	   speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
	   half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
	       0.
	   keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
	       array or object.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = SpaceWeather( )
	return provider.fetch( mode=mode, start_date=start_date, end_date=end_date, time=time, location=location, catalog=catalog, notification_type=notification_type, most_accurate_only=most_accurate_only, complete_entry_only=complete_entry_only, speed=speed, half_angle=half_angle, keyword=keyword )

TOOL_SCHEMAS = [
    {
        "name": "space_weather_fetch_endpoint",
        "description": "Retrieve a DONKI endpoint response.",
        "parameters": {
            "type": "object",
            "properties": {
                "endpoint": {
                    "type": "string",
                    "description": "CME, CMEAnalysis, GST, IPS, FLR, SEP, MPC, RBE, HSS,"
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date parsed as YYYY-MM-DD; supply with end_date."
                },
                "end_date": {
                    "type": "string",
                    "description": "End date parsed as YYYY-MM-DD, on or after start_date."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                },
                "location": {
                    "type": "string",
                    "description": "Optional IPS location filter. Defaults to an empty string."
                },
                "catalog": {
                    "type": "string",
                    "description": "Optional IPS or CMEAnalysis catalog filter. Defaults to an empty string."
                },
                "notification_type": {
                    "type": "string",
                    "description": "Optional notifications type filter. Defaults to an empty"
                },
                "most_accurate_only": {
                    "type": "boolean",
                    "description": "Restrict CME analyses to most accurate entries. Defaults to"
                },
                "complete_entry_only": {
                    "type": "boolean",
                    "description": "Restrict CME analyses to complete entries. Defaults to True."
                },
                "speed": {
                    "type": "integer",
                    "description": "Nonnegative CMEAnalysis speed filter. Defaults to 0."
                },
                "half_angle": {
                    "type": "integer",
                    "description": "CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to"
                },
                "keyword": {
                    "type": "string",
                    "description": "Optional CMEAnalysis keyword. Defaults to an empty string."
                }
            },
            "required": [
                "endpoint",
                "start_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "space_weather_fetch",
        "description": "Dispatch a DONKI retrieval operation.",
        "parameters": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "description": "cme, cme_analysis, gst, ips, flr, sep, mpc, rbe, hss, wsa_enlil, or"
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
                },
                "location": {
                    "type": "string",
                    "description": "Optional IPS location filter. Defaults to 'ALL'."
                },
                "catalog": {
                    "type": "string",
                    "description": "Optional IPS or CMEAnalysis catalog filter. Defaults to 'ALL'."
                },
                "notification_type": {
                    "type": "string",
                    "description": "Optional notifications type filter. Defaults to 'all'."
                },
                "most_accurate_only": {
                    "type": "boolean",
                    "description": "Restrict CME analyses to most accurate entries. Defaults to"
                },
                "complete_entry_only": {
                    "type": "boolean",
                    "description": "Restrict CME analyses to complete entries. Defaults to True."
                },
                "speed": {
                    "type": "integer",
                    "description": "Nonnegative CMEAnalysis speed filter. Defaults to 0."
                },
                "half_angle": {
                    "type": "integer",
                    "description": "CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to"
                },
                "keyword": {
                    "type": "string",
                    "description": "Optional CMEAnalysis keyword. Defaults to an empty string."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'space_weather_fetch_endpoint': space_weather_fetch_endpoint,
	'space_weather_fetch': space_weather_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'space_weather_fetch_endpoint', 'space_weather_fetch' ]
