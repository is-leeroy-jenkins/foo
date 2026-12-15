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
from .fetchers import OpenWeather


def open_weather_geocode_location( location: str, count: int=10 ) -> Dict[ str, Any ] | None:
	"""Resolve a location using Open-Meteo geocoding.
	
	Purpose:
	   Request location candidates with a fixed twenty-second timeout, validate the response
	   object and results list, retain coordinates and available timezone from the first
	   candidate.
	
	Args:
	   location (str): Nonblank location name to search.
	   count (int): Positive number of geocoding candidates requested. Defaults to 10.
	
	Returns:
	   Dict[str, Any] | None: First geocoding record, or None when no candidates are returned.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = OpenWeather( )
	return provider.geocode_location( location=location, count=count )


def open_weather_fetch_current( lat: float, long: float, zone: str='auto', past_days: int=0 ) -> Dict[ str, Any ] | None:
	"""Retrieve current weather by coordinates.
	
	Purpose:
	   Validate coordinates and timezone, submit current variables and preceding-day setting to
	   the forecast endpoint using a fixed thirty-second timeout, and package the response.
	
	Args:
	   lat (float): Finite latitude in decimal degrees, from -90 through 90.
	   long (float): Finite longitude in decimal degrees, from -180 through 180.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	   past_days (int): Requested number of preceding days. Defaults to 0.
	
	Returns:
	   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
	       parameters, and decoded weather data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = OpenWeather( )
	return provider.fetch_current( lat=lat, long=long, zone=zone, past_days=past_days )


def open_weather_fetch_hourly( lat: float, long: float, zone: str='auto', forecast_days: int=7, past_days: int=0 ) -> Dict[ str, Any ] | None:
	"""Retrieve hourly weather by coordinates.
	
	Purpose:
	   Validate coordinates and timezone, submit configured hourly variables and requested
	   forecast and preceding days using a fixed thirty-second timeout.
	
	Args:
	   lat (float): Finite latitude in decimal degrees, from -90 through 90.
	   long (float): Finite longitude in decimal degrees, from -180 through 180.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	   forecast_days (int): Requested number of forecast days. Defaults to 7.
	   past_days (int): Requested number of preceding days. Defaults to 0.
	
	Returns:
	   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
	       parameters, and decoded weather data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = OpenWeather( )
	return provider.fetch_hourly( lat=lat, long=long, zone=zone, forecast_days=forecast_days, past_days=past_days )


def open_weather_fetch_daily( lat: float, long: float, zone: str='auto', forecast_days: int=7, past_days: int=0 ) -> Dict[ str, Any ] | None:
	"""Retrieve daily weather by coordinates.
	
	Purpose:
	   Validate coordinates and timezone, submit configured daily variables and requested
	   forecast and preceding days using a fixed thirty-second timeout.
	
	Args:
	   lat (float): Finite latitude in decimal degrees, from -90 through 90.
	   long (float): Finite longitude in decimal degrees, from -180 through 180.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	   forecast_days (int): Requested number of forecast days. Defaults to 7.
	   past_days (int): Requested number of preceding days. Defaults to 0.
	
	Returns:
	   Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
	       parameters, and decoded weather data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = OpenWeather( )
	return provider.fetch_daily( lat=lat, long=long, zone=zone, forecast_days=forecast_days, past_days=past_days )


def open_weather_fetch( location: str, mode: str='current', zone: str='auto', forecast_days: int=7, past_days: int=0, count: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve weather for a named location.
	
	Purpose:
	   Geocode the location, return a diagnostic dictionary if no usable coordinates are
	   available, otherwise dispatch the selected weather mode and attach geocoding metadata.
	
	Args:
	   location (str): Nonblank location name to search.
	   mode (str): current, hourly, or daily. Defaults to 'current'.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	   forecast_days (int): Requested number of forecast days. Defaults to 7.
	   past_days (int): Requested number of preceding days. Defaults to 0.
	   count (int): Positive number of geocoding candidates requested. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Packaged weather response with geocoding metadata, or a diagnostic
	       message and empty data when geocoding fails to resolve coordinates.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = OpenWeather( )
	return provider.fetch( location=location, mode=mode, zone=zone, forecast_days=forecast_days, past_days=past_days, count=count )

TOOL_SCHEMAS = [
    {
        "name": "open_weather_geocode_location",
        "description": "Resolve a location using Open-Meteo geocoding.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "Nonblank location name to search."
                },
                "count": {
                    "type": "integer",
                    "description": "Positive number of geocoding candidates requested. Defaults to 10."
                }
            },
            "required": [
                "location"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_weather_fetch_current",
        "description": "Retrieve current weather by coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "lat": {
                    "type": "number",
                    "description": "Finite latitude in decimal degrees, from -90 through 90."
                },
                "long": {
                    "type": "number",
                    "description": "Finite longitude in decimal degrees, from -180 through 180."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                },
                "past_days": {
                    "type": "integer",
                    "description": "Requested number of preceding days. Defaults to 0."
                }
            },
            "required": [
                "lat",
                "long"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_weather_fetch_hourly",
        "description": "Retrieve hourly weather by coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "lat": {
                    "type": "number",
                    "description": "Finite latitude in decimal degrees, from -90 through 90."
                },
                "long": {
                    "type": "number",
                    "description": "Finite longitude in decimal degrees, from -180 through 180."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                },
                "forecast_days": {
                    "type": "integer",
                    "description": "Requested number of forecast days. Defaults to 7."
                },
                "past_days": {
                    "type": "integer",
                    "description": "Requested number of preceding days. Defaults to 0."
                }
            },
            "required": [
                "lat",
                "long"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_weather_fetch_daily",
        "description": "Retrieve daily weather by coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "lat": {
                    "type": "number",
                    "description": "Finite latitude in decimal degrees, from -90 through 90."
                },
                "long": {
                    "type": "number",
                    "description": "Finite longitude in decimal degrees, from -180 through 180."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                },
                "forecast_days": {
                    "type": "integer",
                    "description": "Requested number of forecast days. Defaults to 7."
                },
                "past_days": {
                    "type": "integer",
                    "description": "Requested number of preceding days. Defaults to 0."
                }
            },
            "required": [
                "lat",
                "long"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_weather_fetch",
        "description": "Retrieve weather for a named location.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "Nonblank location name to search."
                },
                "mode": {
                    "type": "string",
                    "description": "current, hourly, or daily. Defaults to 'current'."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                },
                "forecast_days": {
                    "type": "integer",
                    "description": "Requested number of forecast days. Defaults to 7."
                },
                "past_days": {
                    "type": "integer",
                    "description": "Requested number of preceding days. Defaults to 0."
                },
                "count": {
                    "type": "integer",
                    "description": "Positive number of geocoding candidates requested. Defaults to 10."
                }
            },
            "required": [
                "location"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'open_weather_geocode_location': open_weather_geocode_location,
	'open_weather_fetch_current': open_weather_fetch_current,
	'open_weather_fetch_hourly': open_weather_fetch_hourly,
	'open_weather_fetch_daily': open_weather_fetch_daily,
	'open_weather_fetch': open_weather_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'open_weather_geocode_location', 'open_weather_fetch_current', 'open_weather_fetch_hourly', 'open_weather_fetch_daily', 'open_weather_fetch' ]
