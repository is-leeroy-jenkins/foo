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
from .fetchers import GoogleMaps


def google_maps_geocode_location( address: str ) -> Tuple[ float, float ]:
	"""Resolve an address to geographic coordinates.
	
	Purpose:
	   Submit an address to the Geocoding API, check HTTP and provider status, select the first
	   result, and store its latitude and longitude.
	
	Args:
	   address (str): Nonblank address or location text.
	
	Returns:
	   Tuple[float, float]: Latitude followed by longitude in decimal degrees.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, provider status, response structure, or
	       coordinate extraction fails.
	"""
	provider = GoogleMaps( )
	return provider.geocode_location( address=address )


def google_maps_geocode_coordinates( lat: float, long: float ) -> str | None:
	"""Resolve geographic coordinates to an address.
	
	Purpose:
	   Submit the latitude and longitude to the Geocoding API and retain the formatted address
	   from the first returned result.
	
	Args:
	   lat (float): Latitude in decimal degrees.
	   long (float): Longitude in decimal degrees.
	
	Returns:
	   str: Formatted address from the first result, or an empty string if that result has no
	       formatted address.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, JSON decoding, or address extraction fails,
	       including when no results are returned.
	"""
	provider = GoogleMaps( )
	return provider.geocode_coordinates( lat=lat, long=long )


def google_maps_validate_address( address: List[ str ] ) -> Dict[ Any, Any ] | None:
	"""Submit postal address lines for validation.
	
	Purpose:
	   Send the supplied address lines as JSON to the Address Validation API and retain its
	   decoded response.
	
	Args:
	   address (List[str]): Nonempty list of postal address lines.
	
	Returns:
	   Dict[Any, Any]: Decoded Address Validation API response, including any provider validation
	       findings.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
	"""
	provider = GoogleMaps( )
	return provider.validate_address( address=address )


def google_maps_request_directions( origin: str, destination: str, mode: str='driving' ) -> Dict[ str, Any ] | None:
	"""Retrieve directions between two locations.
	
	Purpose:
	   Submit origin, destination, and travel mode to the Directions API and retain the first
	   route when one is available.
	
	Args:
	   origin (str): Nonblank starting location.
	   destination (str): Nonblank destination location.
	   mode (str): Nonblank provider travel mode. Defaults to 'driving'.
	
	Returns:
	   Dict[str, Any]: First route dictionary, or an empty dictionary when no route is returned.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, JSON decoding, or route extraction fails.
	"""
	provider = GoogleMaps( )
	return provider.request_directions( origin=origin, destination=destination, mode=mode )

TOOL_SCHEMAS = [
    {
        "name": "google_maps_geocode_location",
        "description": "Resolve an address to geographic coordinates.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "Nonblank address or location text."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_maps_geocode_coordinates",
        "description": "Resolve geographic coordinates to an address.",
        "parameters": {
            "type": "object",
            "properties": {
                "lat": {
                    "type": "number",
                    "description": "Latitude in decimal degrees."
                },
                "long": {
                    "type": "number",
                    "description": "Longitude in decimal degrees."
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
        "name": "google_maps_validate_address",
        "description": "Submit postal address lines for validation.",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Nonempty list of postal address lines."
                }
            },
            "required": [
                "address"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "google_maps_request_directions",
        "description": "Retrieve directions between two locations.",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {
                    "type": "string",
                    "description": "Nonblank starting location."
                },
                "destination": {
                    "type": "string",
                    "description": "Nonblank destination location."
                },
                "mode": {
                    "type": "string",
                    "description": "Nonblank provider travel mode. Defaults to 'driving'."
                }
            },
            "required": [
                "origin",
                "destination"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'google_maps_geocode_location': google_maps_geocode_location,
	'google_maps_geocode_coordinates': google_maps_geocode_coordinates,
	'google_maps_validate_address': google_maps_validate_address,
	'google_maps_request_directions': google_maps_request_directions,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'google_maps_geocode_location', 'google_maps_geocode_coordinates', 'google_maps_validate_address', 'google_maps_request_directions' ]
