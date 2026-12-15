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
from .fetchers import OpenSky


def open_sky_fetch_states( icao24: str='', time_value: int=None, lamin: float | None=None, lomin: float | None=None, lamax: float | None=None, lomax: float | None=None, extended: bool=False ) -> Dict[ str, Any ] | None:
	"""Retrieve OpenSky aircraft state vectors.
	
	Purpose:
	   Apply optional aircraft address and epoch filters, require all four geographic bounds
	   when any is supplied, submit extended=1 for truthy extended values, request state
	   vectors and normalize the response.
	
	Args:
	   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
	       Defaults to an empty string; omit for all aircraft.
	   time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
	       Defaults to None.
	   lamin (float | None): Finite minimum latitude from -90 through 90 degrees; booleans are
	       rejected. Defaults to None; all four bounds must be supplied together or omitted.
	   lomin (float | None): Finite minimum longitude from -180 through 180 degrees; booleans
	       are rejected. Defaults to None; all four bounds must be supplied together or
	       omitted.
	   lamax (float | None): Finite maximum latitude from -90 through 90 degrees, greater than
	       lamin; booleans are rejected. Defaults to None; all four bounds must be supplied
	       together or omitted.
	   lomax (float | None): Finite maximum longitude from -180 through 180 degrees, greater
	       than lomin; booleans are rejected. Defaults to None; all four bounds must be
	       supplied together or omitted.
	   extended (bool): When truthy, submit extended=1. Defaults to False.
	
	Returns:
	   Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
	       dictionaries.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenSky( )
	return provider.fetch_states( icao24=icao24, time_value=time_value, lamin=lamin, lomin=lomin, lamax=lamax, lomax=lomax, extended=extended )


def open_sky_fetch_flights_aircraft( icao24: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
	"""Retrieve historical flights for an aircraft.
	
	Purpose:
	   Validate aircraft address and epoch range, enforce a maximum interval of 172800 seconds,
	   request aircraft flights, and normalize records.
	
	Args:
	   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
	   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
	       are rejected.
	   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
	       rejected. Interval cannot exceed two days.
	
	Returns:
	   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenSky( )
	return provider.fetch_flights_aircraft( icao24=icao24, begin=begin, end=end )


def open_sky_fetch_arrivals_airport( airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
	"""Retrieve historical arrivals at an airport.
	
	Purpose:
	   Validate airport code and epoch range, enforce a maximum interval of 172800 seconds,
	   request arrivals, and normalize records.
	
	Args:
	   airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
	   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
	       are rejected.
	   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
	       rejected. Interval cannot exceed two days.
	
	Returns:
	   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenSky( )
	return provider.fetch_arrivals_airport( airport=airport, begin=begin, end=end )


def open_sky_fetch_departures_airport( airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None:
	"""Retrieve historical departures from an airport.
	
	Purpose:
	   Validate airport code and epoch range, request departures, and normalize records. No
	   maximum interval is enforced locally.
	
	Args:
	   airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
	   begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
	       are rejected.
	   end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
	       rejected.
	
	Returns:
	   Dict[str, Any]: Mode, count, and normalized flight record dictionaries.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenSky( )
	return provider.fetch_departures_airport( airport=airport, begin=begin, end=end )


def open_sky_fetch_track_aircraft( icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None:
	"""Retrieve an aircraft track.
	
	Purpose:
	   Validate the aircraft address and optional epoch, use zero when time_value is None,
	   request the track endpoint, and normalize path records.
	
	Args:
	   icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
	   time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
	       Defaults to None. None is submitted as zero.
	
	Returns:
	   Dict[str, Any]: Mode, aircraft address, callsign, start and end times, count, and
	       normalized track-point dictionaries.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenSky( )
	return provider.fetch_track_aircraft( icao24=icao24, time_value=time_value )

TOOL_SCHEMAS = [
    {
        "name": "open_sky_fetch_states",
        "description": "Retrieve OpenSky aircraft state vectors.",
        "parameters": {
            "type": "object",
            "properties": {
                "icao24": {
                    "type": "string",
                    "description": "Six-character hexadecimal aircraft address, trimmed and lowercased."
                },
                "time_value": {
                    "anyOf": [
                        {
                            "type": "integer"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Optional nonnegative Unix epoch seconds; booleans are rejected."
                },
                "lamin": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite minimum latitude from -90 through 90 degrees; booleans are"
                },
                "lomin": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite minimum longitude from -180 through 180 degrees; booleans"
                },
                "lamax": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite maximum latitude from -90 through 90 degrees, greater than"
                },
                "lomax": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite maximum longitude from -180 through 180 degrees, greater"
                },
                "extended": {
                    "type": "boolean",
                    "description": "When truthy, submit extended=1. Defaults to False."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "open_sky_fetch_flights_aircraft",
        "description": "Retrieve historical flights for an aircraft.",
        "parameters": {
            "type": "object",
            "properties": {
                "icao24": {
                    "type": "string",
                    "description": "Six-character hexadecimal aircraft address, trimmed and lowercased."
                },
                "begin": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds at the beginning of the interval; booleans"
                },
                "end": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds strictly greater than begin; booleans are"
                }
            },
            "required": [
                "icao24",
                "begin",
                "end"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_sky_fetch_arrivals_airport",
        "description": "Retrieve historical arrivals at an airport.",
        "parameters": {
            "type": "object",
            "properties": {
                "airport": {
                    "type": "string",
                    "description": "Four-character alphanumeric ICAO airport code, trimmed and uppercased."
                },
                "begin": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds at the beginning of the interval; booleans"
                },
                "end": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds strictly greater than begin; booleans are"
                }
            },
            "required": [
                "airport",
                "begin",
                "end"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_sky_fetch_departures_airport",
        "description": "Retrieve historical departures from an airport.",
        "parameters": {
            "type": "object",
            "properties": {
                "airport": {
                    "type": "string",
                    "description": "Four-character alphanumeric ICAO airport code, trimmed and uppercased."
                },
                "begin": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds at the beginning of the interval; booleans"
                },
                "end": {
                    "type": "integer",
                    "description": "Nonnegative Unix epoch seconds strictly greater than begin; booleans are"
                }
            },
            "required": [
                "airport",
                "begin",
                "end"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_sky_fetch_track_aircraft",
        "description": "Retrieve an aircraft track.",
        "parameters": {
            "type": "object",
            "properties": {
                "icao24": {
                    "type": "string",
                    "description": "Six-character hexadecimal aircraft address, trimmed and lowercased."
                },
                "time_value": {
                    "anyOf": [
                        {
                            "type": "integer"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Optional nonnegative Unix epoch seconds; booleans are rejected."
                }
            },
            "required": [
                "icao24"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'open_sky_fetch_states': open_sky_fetch_states,
	'open_sky_fetch_flights_aircraft': open_sky_fetch_flights_aircraft,
	'open_sky_fetch_arrivals_airport': open_sky_fetch_arrivals_airport,
	'open_sky_fetch_departures_airport': open_sky_fetch_departures_airport,
	'open_sky_fetch_track_aircraft': open_sky_fetch_track_aircraft,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'open_sky_fetch_states', 'open_sky_fetch_flights_aircraft', 'open_sky_fetch_arrivals_airport', 'open_sky_fetch_departures_airport', 'open_sky_fetch_track_aircraft' ]
