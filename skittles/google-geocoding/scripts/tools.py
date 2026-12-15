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
from .fetchers import GoogleGeocoding


def google_geocoding_fetch_forward( query: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Geocode an address or location query.
	
	Purpose:
	   Submit the query as the address parameter with the requested language and optional
	   region.
	
	Args:
	   query (str): Nonblank address or location query.
	   language (str): Requested response language. Defaults to 'en'.
	   region (str): Optional region bias passed to the provider. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
	       results list, and raw decoded response.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = GoogleGeocoding( )
	return provider.fetch_forward( query=query, language=language, region=region, time=time )


def google_geocoding_fetch_reverse( latitude: float, longitude: float, language: str='en', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Reverse-geocode geographic coordinates.
	
	Purpose:
	   Validate finite geographic coordinates, construct the latlng parameter, and attach
	   optional result and location type filters.
	
	Args:
	   latitude (float): Finite latitude in decimal degrees, from -90 through 90.
	   longitude (float): Finite longitude in decimal degrees, from -180 through 180.
	   language (str): Requested response language. Defaults to 'en'.
	   result_type (str): Optional reverse-geocoding result type filter. Defaults to an empty
	       string.
	   location_type (str): Optional reverse-geocoding location type filter. Defaults to an
	       empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
	       results list, and raw decoded response.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = GoogleGeocoding( )
	return provider.fetch_reverse( latitude=latitude, longitude=longitude, language=language, result_type=result_type, location_type=location_type, time=time )


def google_geocoding_fetch_place( place_id: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Geocode a Google place identifier.
	
	Purpose:
	   Submit a place identifier with the requested language and optional region.
	
	Args:
	   place_id (str): Nonblank Google place identifier.
	   language (str): Requested response language. Defaults to 'en'.
	   region (str): Optional region bias passed to the provider. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
	       results list, and raw decoded response.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = GoogleGeocoding( )
	return provider.fetch_place( place_id=place_id, language=language, region=region, time=time )

TOOL_SCHEMAS = [
    {
        "name": "google_geocoding_fetch_forward",
        "description": "Geocode an address or location query.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank address or location query."
                },
                "language": {
                    "type": "string",
                    "description": "Requested response language. Defaults to 'en'."
                },
                "region": {
                    "type": "string",
                    "description": "Optional region bias passed to the provider. Defaults to an empty string."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "query"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_geocoding_fetch_reverse",
        "description": "Reverse-geocode geographic coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number",
                    "description": "Finite latitude in decimal degrees, from -90 through 90."
                },
                "longitude": {
                    "type": "number",
                    "description": "Finite longitude in decimal degrees, from -180 through 180."
                },
                "language": {
                    "type": "string",
                    "description": "Requested response language. Defaults to 'en'."
                },
                "result_type": {
                    "type": "string",
                    "description": "Optional reverse-geocoding result type filter. Defaults to an empty"
                },
                "location_type": {
                    "type": "string",
                    "description": "Optional reverse-geocoding location type filter. Defaults to an"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 10."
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
        "name": "google_geocoding_fetch_place",
        "description": "Geocode a Google place identifier.",
        "parameters": {
            "type": "object",
            "properties": {
                "place_id": {
                    "type": "string",
                    "description": "Nonblank Google place identifier."
                },
                "language": {
                    "type": "string",
                    "description": "Requested response language. Defaults to 'en'."
                },
                "region": {
                    "type": "string",
                    "description": "Optional region bias passed to the provider. Defaults to an empty string."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "place_id"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'google_geocoding_fetch_forward': google_geocoding_fetch_forward,
	'google_geocoding_fetch_reverse': google_geocoding_fetch_reverse,
	'google_geocoding_fetch_place': google_geocoding_fetch_place,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'google_geocoding_fetch_forward', 'google_geocoding_fetch_reverse', 'google_geocoding_fetch_place' ]
