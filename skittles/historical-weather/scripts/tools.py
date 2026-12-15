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
import datetime as dt
from .fetchers import HistoricalWeather


def historical_weather_geocode_location( location: str, count: int=10 ) -> Dict[ str, Any ] | None:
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
	provider = HistoricalWeather( )
	return provider.geocode_location( location=location, count=count )


def historical_weather_fetch_historical( lat: float, long: float, date: str, zone: str='auto' ) -> Dict[ str, Any ] | None:
	"""Retrieve historical weather for one date.
	
	Purpose:
	   Validate geographic bounds and the datetime.date input, use its ISO representation as
	   both archive start and end date, and request daily and hourly metrics with a fixed
	   thirty-second timeout.
	
	Args:
	   lat (float): Finite latitude in decimal degrees, from -90 through 90.
	   long (float): Finite longitude in decimal degrees, from -180 through 180.
	   date (str): Target calendar date in ISO YYYY-MM-DD format.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	
	Returns:
	   Dict[str, Any]: Location, coordinates, timezone, target date, endpoint URL, submitted
	       parameters, and decoded archive data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = HistoricalWeather( )
	return provider.fetch_historical( lat=lat, long=long, date=dt.date.fromisoformat( date ), zone=zone )


def historical_weather_fetch( location: str, date: str, zone: str='auto', count: int=10 ) -> Dict[ str, Any ] | None:
	"""Retrieve historical weather for a named location.
	
	Purpose:
	   Resolve the location, return a diagnostic dictionary if no usable coordinates are
	   available, otherwise retrieve the requested date and attach geocoding metadata.
	
	Args:
	   location (str): Nonblank location name to search.
	   date (str): Target calendar date in ISO YYYY-MM-DD format.
	   zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	   count (int): Positive number of geocoding candidates requested. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Historical response with geocoding metadata, or a diagnostic message and
	       empty data when coordinates cannot be resolved.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = HistoricalWeather( )
	return provider.fetch( location=location, date=dt.date.fromisoformat( date ), zone=zone, count=count )

TOOL_SCHEMAS = [
    {
        "name": "historical_weather_geocode_location",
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
        "name": "historical_weather_fetch_historical",
        "description": "Retrieve historical weather for one date.",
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
                "date": {
                    "type": "string",
                    "format": "date",
                    "description": "Target calendar date."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                }
            },
            "required": [
                "lat",
                "long",
                "date"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "historical_weather_fetch",
        "description": "Retrieve historical weather for a named location.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "Nonblank location name to search."
                },
                "date": {
                    "type": "string",
                    "format": "date",
                    "description": "Target calendar date."
                },
                "zone": {
                    "type": "string",
                    "description": "Nonblank provider timezone setting. Defaults to 'auto'."
                },
                "count": {
                    "type": "integer",
                    "description": "Positive number of geocoding candidates requested. Defaults to 10."
                }
            },
            "required": [
                "location",
                "date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'historical_weather_geocode_location': historical_weather_geocode_location,
	'historical_weather_fetch_historical': historical_weather_fetch_historical,
	'historical_weather_fetch': historical_weather_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'historical_weather_geocode_location', 'historical_weather_fetch_historical', 'historical_weather_fetch' ]
