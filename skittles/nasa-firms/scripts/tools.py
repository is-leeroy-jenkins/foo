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
from .fetchers import Firms


def nasa_firms_fetch_area( source: str, area_coordinates: str='world', day_range: int=1, date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve FIRMS area fire-detection records.
	
	Purpose:
	   Validate source, geographic selector, integer day range and optional date; construct the
	   authenticated area CSV path, retrieve and parse records, and package the response.
	
	Args:
	   source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
	       VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.
	   area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
	       bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
	       with strictly increasing axes. Defaults to 'world'.
	   day_range (int): Integer from 1 through 5; booleans are rejected. Defaults to 1.
	   date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
	       string.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
	       summary, shaped rows, and raw CSV text.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = Firms( )
	return provider.fetch_area( source=source, area_coordinates=area_coordinates, day_range=day_range, date=date, time=time )


def nasa_firms_fetch_data_availability( sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve FIRMS sensor data availability.
	
	Purpose:
	   Validate sensor, construct the authenticated data_availability CSV path, retrieve and
	   parse records, and package the result.
	
	Args:
	   sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
	       and uppercased. Defaults to 'ALL'.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
	       summary, shaped rows, and raw CSV text.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = Firms( )
	return provider.fetch_data_availability( sensor=sensor, time=time )

TOOL_SCHEMAS = [
    {
        "name": "nasa_firms_fetch_area",
        "description": "Retrieve FIRMS area fire-detection records.",
        "parameters": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,"
                },
                "area_coordinates": {
                    "type": "string",
                    "description": "Case-insensitive world or comma-separated west,south,east,north"
                },
                "day_range": {
                    "type": "integer",
                    "description": "Integer from 1 through 5; booleans are rejected. Defaults to 1."
                },
                "date": {
                    "type": "string",
                    "description": "Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "source"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "nasa_firms_fetch_data_availability",
        "description": "Retrieve FIRMS sensor data availability.",
        "parameters": {
            "type": "object",
            "properties": {
                "sensor": {
                    "type": "string",
                    "description": "ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'nasa_firms_fetch_area': nasa_firms_fetch_area,
	'nasa_firms_fetch_data_availability': nasa_firms_fetch_data_availability,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'nasa_firms_fetch_area', 'nasa_firms_fetch_data_availability' ]
