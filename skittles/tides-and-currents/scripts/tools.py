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
from .fetchers import TidesAndCurrents


def tides_and_currents_fetch_station( station_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve NOAA station metadata.
	
	Purpose:
	   Validate station ID, request its metadata JSON endpoint, shape one station row, and
	   package the response.
	
	Args:
	   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
	       hyphens after trimming.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
	       and raw response.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = TidesAndCurrents( )
	return provider.fetch_station( station_id=station_id, time=time )


def tides_and_currents_fetch_water_level( station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve water-level observations.
	
	Purpose:
	   Validate station, dates, datum, units and timezone; request the water_level product and
	   shape the returned observation records.
	
	Args:
	   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
	       hyphens after trimming.
	   begin_date (str): Valid calendar date in YYYYMMDD format.
	   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
	   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
	       Defaults to 'MLLW'.
	   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
	   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
	       and raw response.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = TidesAndCurrents( )
	return provider.fetch_water_level( station_id=station_id, begin_date=begin_date, end_date=end_date, datum=datum, units=units, time_zone=time_zone, time=time )


def tides_and_currents_fetch_tide_predictions( station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve tide predictions.
	
	Purpose:
	   Validate station, dates, datum, units, timezone and interval; request the predictions
	   product and shape the returned records.
	
	Args:
	   station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
	       hyphens after trimming.
	   begin_date (str): Valid calendar date in YYYYMMDD format.
	   end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
	   datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
	       Defaults to 'MLLW'.
	   units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
	   time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
	   interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to
	       'hilo'.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
	       and raw response.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = TidesAndCurrents( )
	return provider.fetch_tide_predictions( station_id=station_id, begin_date=begin_date, end_date=end_date, datum=datum, units=units, time_zone=time_zone, interval=interval, time=time )

TOOL_SCHEMAS = [
    {
        "name": "tides_and_currents_fetch_station",
        "description": "Retrieve NOAA station metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "station_id": {
                    "type": "string",
                    "description": "Station identifier containing 3–20 letters, digits, underscores, or"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "station_id"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "tides_and_currents_fetch_water_level",
        "description": "Retrieve water-level observations.",
        "parameters": {
            "type": "object",
            "properties": {
                "station_id": {
                    "type": "string",
                    "description": "Station identifier containing 3–20 letters, digits, underscores, or"
                },
                "begin_date": {
                    "type": "string",
                    "description": "Valid calendar date in YYYYMMDD format."
                },
                "end_date": {
                    "type": "string",
                    "description": "Valid calendar date in YYYYMMDD format, on or after begin_date."
                },
                "datum": {
                    "type": "string",
                    "description": "MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased."
                },
                "units": {
                    "type": "string",
                    "description": "metric or english; trimmed and lowercased. Defaults to 'metric'."
                },
                "time_zone": {
                    "type": "string",
                    "description": "gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "station_id",
                "begin_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "tides_and_currents_fetch_tide_predictions",
        "description": "Retrieve tide predictions.",
        "parameters": {
            "type": "object",
            "properties": {
                "station_id": {
                    "type": "string",
                    "description": "Station identifier containing 3–20 letters, digits, underscores, or"
                },
                "begin_date": {
                    "type": "string",
                    "description": "Valid calendar date in YYYYMMDD format."
                },
                "end_date": {
                    "type": "string",
                    "description": "Valid calendar date in YYYYMMDD format, on or after begin_date."
                },
                "datum": {
                    "type": "string",
                    "description": "MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased."
                },
                "units": {
                    "type": "string",
                    "description": "metric or english; trimmed and lowercased. Defaults to 'metric'."
                },
                "time_zone": {
                    "type": "string",
                    "description": "gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'."
                },
                "interval": {
                    "type": "string",
                    "description": "hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "station_id",
                "begin_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'tides_and_currents_fetch_station': tides_and_currents_fetch_station,
	'tides_and_currents_fetch_water_level': tides_and_currents_fetch_water_level,
	'tides_and_currents_fetch_tide_predictions': tides_and_currents_fetch_tide_predictions,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'tides_and_currents_fetch_station', 'tides_and_currents_fetch_water_level', 'tides_and_currents_fetch_tide_predictions' ]
