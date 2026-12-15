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
from .fetchers import AirNow


def air_now_fetch_current_zip( zip_code: str, distance: int=25, time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve current observations by ZIP code.
	
	Purpose:
	   Trim and validate the ZIP code, validate positive integer distance, request current
	   observations, and package the records.
	
	Args:
	   zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
	   distance (int): Positive integer search distance passed to AirNow; booleans are
	       rejected. Defaults to 25.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
	       rows, and raw record list.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = AirNow( )
	return provider.fetch_current_zip( zip_code=zip_code, distance=distance, time=time )


def air_now_fetch_current_latlon( latitude: float, longitude: float, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve current observations by coordinates.
	
	Purpose:
	   Validate finite geographic coordinates and positive integer distance, request current
	   observations, and package the records.
	
	Args:
	   latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
	   longitude (float): Finite longitude from -180 through 180 degrees; booleans are
	       rejected.
	   distance (int): Positive integer search distance passed to AirNow; booleans are
	       rejected. Defaults to 25.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
	       rows, and raw record list.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = AirNow( )
	return provider.fetch_current_latlon( latitude=latitude, longitude=longitude, distance=distance, time=time )


def air_now_fetch_forecast_zip( zip_code: str, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve forecasts by ZIP code.
	
	Purpose:
	   Validate ZIP code and positive integer distance, trim the required forecast date,
	   request forecasts, and package the records.
	
	Args:
	   zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
	   date (str): Nonblank forecast date string, trimmed before submission; no calendar
	       parsing is performed.
	   distance (int): Positive integer search distance passed to AirNow; booleans are
	       rejected. Defaults to 25.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
	       rows, and raw record list.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = AirNow( )
	return provider.fetch_forecast_zip( zip_code=zip_code, date=date, distance=distance, time=time )


def air_now_fetch_forecast_latlon( latitude: float, longitude: float, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve forecasts by coordinates.
	
	Purpose:
	   Validate geographic coordinates and positive integer distance, trim the required
	   forecast date, request forecasts, and package the records.
	
	Args:
	   latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
	   longitude (float): Finite longitude from -180 through 180 degrees; booleans are
	       rejected.
	   date (str): Nonblank forecast date string, trimmed before submission; no calendar
	       parsing is performed.
	   distance (int): Positive integer search distance passed to AirNow; booleans are
	       rejected. Defaults to 25.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
	       rows, and raw record list.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = AirNow( )
	return provider.fetch_forecast_latlon( latitude=latitude, longitude=longitude, date=date, distance=distance, time=time )

TOOL_SCHEMAS = [
    {
        "name": "air_now_fetch_current_zip",
        "description": "Retrieve current observations by ZIP code.",
        "parameters": {
            "type": "object",
            "properties": {
                "zip_code": {
                    "type": "string",
                    "description": "ZIP code containing exactly five digits after trimming whitespace."
                },
                "distance": {
                    "type": "integer",
                    "description": "Positive integer search distance passed to AirNow; booleans are"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [
                "zip_code"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "air_now_fetch_current_latlon",
        "description": "Retrieve current observations by coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number",
                    "description": "Finite latitude from -90 through 90 degrees; booleans are rejected."
                },
                "longitude": {
                    "type": "number",
                    "description": "Finite longitude from -180 through 180 degrees; booleans are"
                },
                "distance": {
                    "type": "integer",
                    "description": "Positive integer search distance passed to AirNow; booleans are"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [
                "latitude",
                "longitude"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "air_now_fetch_forecast_zip",
        "description": "Retrieve forecasts by ZIP code.",
        "parameters": {
            "type": "object",
            "properties": {
                "zip_code": {
                    "type": "string",
                    "description": "ZIP code containing exactly five digits after trimming whitespace."
                },
                "date": {
                    "type": "string",
                    "description": "Nonblank forecast date string, trimmed before submission; no calendar"
                },
                "distance": {
                    "type": "integer",
                    "description": "Positive integer search distance passed to AirNow; booleans are"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [
                "zip_code",
                "date"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "air_now_fetch_forecast_latlon",
        "description": "Retrieve forecasts by coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number",
                    "description": "Finite latitude from -90 through 90 degrees; booleans are rejected."
                },
                "longitude": {
                    "type": "number",
                    "description": "Finite longitude from -180 through 180 degrees; booleans are"
                },
                "date": {
                    "type": "string",
                    "description": "Nonblank forecast date string, trimmed before submission; no calendar"
                },
                "distance": {
                    "type": "integer",
                    "description": "Positive integer search distance passed to AirNow; booleans are"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [
                "latitude",
                "longitude",
                "date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'air_now_fetch_current_zip': air_now_fetch_current_zip,
	'air_now_fetch_current_latlon': air_now_fetch_current_latlon,
	'air_now_fetch_forecast_zip': air_now_fetch_forecast_zip,
	'air_now_fetch_forecast_latlon': air_now_fetch_forecast_latlon,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'air_now_fetch_current_zip', 'air_now_fetch_current_latlon', 'air_now_fetch_forecast_zip', 'air_now_fetch_forecast_latlon' ]
