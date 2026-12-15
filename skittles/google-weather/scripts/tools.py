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
from .fetchers import GoogleWeather


def google_weather_fetch_current( address: str, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve current weather conditions.
	
	Purpose:
	   Resolve the address and request current conditions using the specified measurement system
	   and language.
	
	Args:
	   address (str): Nonblank location or address to geocode.
	   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
	   language_code (str): Nonblank response language code. Defaults to 'en'.
	   time (int): Weather HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
	       key, and decoded weather data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = GoogleWeather( )
	return provider.fetch_current( address=address, units_system=units_system, language_code=language_code, time=time )


def google_weather_fetch_hourly_forecast( address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve an hourly weather forecast.
	
	Purpose:
	   Validate the forecast horizon, geocode the address, and request hourly forecast data.
	
	Args:
	   address (str): Nonblank location or address to geocode.
	   hours (int): Forecast horizon from 1 through 240 hours. Defaults to 24.
	   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
	   language_code (str): Nonblank response language code. Defaults to 'en'.
	   time (int): Weather HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
	       key, and decoded weather data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = GoogleWeather( )
	return provider.fetch_hourly_forecast( address=address, hours=hours, units_system=units_system, language_code=language_code, time=time )


def google_weather_fetch_daily_forecast( address: str, days: int=5, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve a daily weather forecast.
	
	Purpose:
	   Validate the forecast horizon, geocode the address, and request daily forecast data.
	
	Args:
	   address (str): Nonblank location or address to geocode.
	   days (int): Forecast horizon from 1 through 10 days. Defaults to 5.
	   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
	   language_code (str): Nonblank response language code. Defaults to 'en'.
	   time (int): Weather HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
	       key, and decoded weather data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = GoogleWeather( )
	return provider.fetch_daily_forecast( address=address, days=days, units_system=units_system, language_code=language_code, time=time )


def google_weather_fetch_hourly_history( address: str, hours: int=24, units_system: str='METRIC', language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve historical hourly weather.
	
	Purpose:
	   Validate the historical horizon, geocode the address, and request hourly weather history.
	
	Args:
	   address (str): Nonblank location or address to geocode.
	   hours (int): Historical horizon from 1 through 24 hours. Defaults to 24.
	   units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
	   language_code (str): Nonblank response language code. Defaults to 'en'.
	   time (int): Weather HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
	       key, and decoded weather data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = GoogleWeather( )
	return provider.fetch_hourly_history( address=address, hours=hours, units_system=units_system, language_code=language_code, time=time )


def google_weather_fetch_alerts( address: str, language_code: str='en', time: int=10 ) -> (Dict[ str, Any ] | None):
	"""Retrieve public weather alerts.
	
	Purpose:
	   Resolve the address and request public alerts in the selected language.
	
	Args:
	   address (str): Nonblank location or address to geocode.
	   language_code (str): Nonblank response language code. Defaults to 'en'.
	   time (int): Weather HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
	       key, and decoded weather data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = GoogleWeather( )
	return provider.fetch_alerts( address=address, language_code=language_code, time=time )

TOOL_SCHEMAS = [
    {
        "name": "google_weather_fetch_current",
        "description": "Retrieve current weather conditions.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank location or address to geocode."
                },
                "units_system": {
                    "type": "string",
                    "description": "Nonblank provider measurement-system setting. Defaults to 'METRIC'."
                },
                "language_code": {
                    "type": "string",
                    "description": "Nonblank response language code. Defaults to 'en'."
                },
                "time": {
                    "type": "integer",
                    "description": "Weather HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_weather_fetch_hourly_forecast",
        "description": "Retrieve an hourly weather forecast.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank location or address to geocode."
                },
                "hours": {
                    "type": "integer",
                    "description": "Forecast horizon from 1 through 240 hours. Defaults to 24."
                },
                "units_system": {
                    "type": "string",
                    "description": "Nonblank provider measurement-system setting. Defaults to 'METRIC'."
                },
                "language_code": {
                    "type": "string",
                    "description": "Nonblank response language code. Defaults to 'en'."
                },
                "time": {
                    "type": "integer",
                    "description": "Weather HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_weather_fetch_daily_forecast",
        "description": "Retrieve a daily weather forecast.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank location or address to geocode."
                },
                "days": {
                    "type": "integer",
                    "description": "Forecast horizon from 1 through 10 days. Defaults to 5."
                },
                "units_system": {
                    "type": "string",
                    "description": "Nonblank provider measurement-system setting. Defaults to 'METRIC'."
                },
                "language_code": {
                    "type": "string",
                    "description": "Nonblank response language code. Defaults to 'en'."
                },
                "time": {
                    "type": "integer",
                    "description": "Weather HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_weather_fetch_hourly_history",
        "description": "Retrieve historical hourly weather.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank location or address to geocode."
                },
                "hours": {
                    "type": "integer",
                    "description": "Historical horizon from 1 through 24 hours. Defaults to 24."
                },
                "units_system": {
                    "type": "string",
                    "description": "Nonblank provider measurement-system setting. Defaults to 'METRIC'."
                },
                "language_code": {
                    "type": "string",
                    "description": "Nonblank response language code. Defaults to 'en'."
                },
                "time": {
                    "type": "integer",
                    "description": "Weather HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_weather_fetch_alerts",
        "description": "Retrieve public weather alerts.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank location or address to geocode."
                },
                "language_code": {
                    "type": "string",
                    "description": "Nonblank response language code. Defaults to 'en'."
                },
                "time": {
                    "type": "integer",
                    "description": "Weather HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'google_weather_fetch_current': google_weather_fetch_current,
	'google_weather_fetch_hourly_forecast': google_weather_fetch_hourly_forecast,
	'google_weather_fetch_daily_forecast': google_weather_fetch_daily_forecast,
	'google_weather_fetch_hourly_history': google_weather_fetch_hourly_history,
	'google_weather_fetch_alerts': google_weather_fetch_alerts,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'google_weather_fetch_current', 'google_weather_fetch_hourly_forecast', 'google_weather_fetch_daily_forecast', 'google_weather_fetch_hourly_history', 'google_weather_fetch_alerts' ]
