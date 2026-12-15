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
from .fetchers import NavalObservatory


def naval_observatory_fetch_celnav( date_value: str, time_value: str, latitude: float, longitude: float, location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve celestial-navigation data.
	
	Purpose:
	   Validate observation inputs, send the date, time, and coordinate pair to the USNO celnav
	   endpoint, check HTTP status and provider errors, and package the JSON object.
	
	Args:
	   date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.
	   time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
	       to six fractional second digits.
	   latitude (float): Finite latitude in decimal degrees, from -90 through 90.
	   longitude (float): Finite longitude in decimal degrees, from -180 through 180.
	   location_label (str): Optional descriptive location label retained in the result. Defaults
	       to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, location label, and decoded
	       celestial-navigation data.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = NavalObservatory( )
	return provider.fetch_celnav( date_value=date_value, time_value=time_value, latitude=latitude, longitude=longitude, location_label=location_label, time=time )

TOOL_SCHEMAS = [
    {
        "name": "naval_observatory_fetch_celnav",
        "description": "Retrieve celestial-navigation data.",
        "parameters": {
            "type": "object",
            "properties": {
                "date_value": {
                    "type": "string",
                    "description": "Observation date parsed as YYYY-MM-DD, with year 1800 through 2050."
                },
                "time_value": {
                    "type": "string",
                    "description": "Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one"
                },
                "latitude": {
                    "type": "number",
                    "description": "Finite latitude in decimal degrees, from -90 through 90."
                },
                "longitude": {
                    "type": "number",
                    "description": "Finite longitude in decimal degrees, from -180 through 180."
                },
                "location_label": {
                    "type": "string",
                    "description": "Optional descriptive location label retained in the result. Defaults"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "date_value",
                "time_value",
                "latitude",
                "longitude"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'naval_observatory_fetch_celnav': naval_observatory_fetch_celnav,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'naval_observatory_fetch_celnav' ]
