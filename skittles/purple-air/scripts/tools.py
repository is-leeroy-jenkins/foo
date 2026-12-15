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
from .fetchers import PurpleAir


def purple_air_fetch_sensors( nwlng: float, nwlat: float, selng: float, selat: float, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve sensors within a geographic bounding box.
	
	Purpose:
	   Validate bounding coordinates and integer filters, normalize requested fields, request
	   sensors, and shape the returned array records.
	
	Args:
	   nwlng (float): Finite northwest longitude from -180 through 180 degrees; less than
	       selng; booleans are rejected.
	   nwlat (float): Finite northwest latitude from -90 through 90 degrees; greater than
	       selat; booleans are rejected.
	   selng (float): Finite southeast longitude from -180 through 180 degrees; booleans are
	       rejected.
	   selat (float): Finite southeast latitude from -90 through 90 degrees; booleans are
	       rejected.
	   location_type (int): Integer location type, 0 or 1; booleans are rejected. Defaults to
	       0.
	   max_age (int): Nonnegative integer age filter passed to PurpleAir. Defaults to 0.
	   modified_since (int): Nonnegative integer modification filter passed to PurpleAir.
	       Defaults to 0.
	   fields (str): Comma-separated field selection; blank uses operation-specific defaults.
	       Defaults to an empty string.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = PurpleAir( )
	return provider.fetch_sensors( nwlng=nwlng, nwlat=nwlat, selng=selng, selat=selat, location_type=location_type, max_age=max_age, modified_since=modified_since, fields=fields, time=time )


def purple_air_fetch_sensor( sensor_index: int, fields: str='', time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve an individual PurpleAir sensor.
	
	Purpose:
	   Validate sensor index, normalize fields, request its endpoint, and shape detail
	   metadata.
	
	Args:
	   sensor_index (int): Positive integer sensor index; booleans are rejected.
	   fields (str): Comma-separated field selection; blank uses operation-specific defaults.
	       Defaults to an empty string.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = PurpleAir( )
	return provider.fetch_sensor( sensor_index=sensor_index, fields=fields, time=time )

TOOL_SCHEMAS = [
    {
        "name": "purple_air_fetch_sensors",
        "description": "Retrieve sensors within a geographic bounding box.",
        "parameters": {
            "type": "object",
            "properties": {
                "nwlng": {
                    "type": "number",
                    "description": "Finite northwest longitude from -180 through 180 degrees; less than"
                },
                "nwlat": {
                    "type": "number",
                    "description": "Finite northwest latitude from -90 through 90 degrees; greater than"
                },
                "selng": {
                    "type": "number",
                    "description": "Finite southeast longitude from -180 through 180 degrees; booleans are"
                },
                "selat": {
                    "type": "number",
                    "description": "Finite southeast latitude from -90 through 90 degrees; booleans are"
                },
                "location_type": {
                    "type": "integer",
                    "description": "Integer location type, 0 or 1; booleans are rejected. Defaults to"
                },
                "max_age": {
                    "type": "integer",
                    "description": "Nonnegative integer age filter passed to PurpleAir. Defaults to 0."
                },
                "modified_since": {
                    "type": "integer",
                    "description": "Nonnegative integer modification filter passed to PurpleAir."
                },
                "fields": {
                    "type": "string",
                    "description": "Comma-separated field selection; blank uses operation-specific defaults."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "nwlng",
                "nwlat",
                "selng",
                "selat"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "purple_air_fetch_sensor",
        "description": "Retrieve an individual PurpleAir sensor.",
        "parameters": {
            "type": "object",
            "properties": {
                "sensor_index": {
                    "type": "integer",
                    "description": "Positive integer sensor index; booleans are rejected."
                },
                "fields": {
                    "type": "string",
                    "description": "Comma-separated field selection; blank uses operation-specific defaults."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "sensor_index"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'purple_air_fetch_sensors': purple_air_fetch_sensors,
	'purple_air_fetch_sensor': purple_air_fetch_sensor,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'purple_air_fetch_sensors', 'purple_air_fetch_sensor' ]
