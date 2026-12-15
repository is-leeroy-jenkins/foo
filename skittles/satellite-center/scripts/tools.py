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
from .fetchers import SatelliteCenter


def satellite_center_fetch_observatories( ) -> Dict[ str, Any ] | None:
	"""Retrieve the spacecraft observatory inventory.
	
	Purpose:
	   Construct SscWs with the current user-agent and timeout, request observatory metadata,
	   check the returned dictionary and status, and retain its Observatory records.
	
	Returns:
	   Dict[str, Any]: Complete SSC observatory response dictionary.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = SatelliteCenter( )
	return provider.fetch_observatories( )


def satellite_center_fetch_ground_stations( ) -> Dict[ str, Any ] | None:
	"""Retrieve the ground-station inventory.
	
	Purpose:
	   Construct SscWs with the current user-agent and timeout, request ground-station metadata,
	   check the returned dictionary and status, and retain its GroundStation records.
	
	Returns:
	   Dict[str, Any]: Complete SSC ground-station response dictionary.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = SatelliteCenter( )
	return provider.fetch_ground_stations( )


def satellite_center_fetch_locations( observatories: str, start_time: str, end_time: str, coordinate_systems: str='gse', resolution_factor: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve spacecraft location data.
	
	Purpose:
	   Validate SSC identifiers, coordinate systems, UTC interval, and resolution factor;
	   construct the REST endpoint and return its decoded response after checking HTTP and
	   provider status.
	
	Args:
	   observatories (str): Nonblank comma-separated SSC identifiers containing letters, digits,
	       underscores, or hyphens.
	   start_time (str): Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before
	       end_time.
	   end_time (str): Ending UTC timestamp in YYYYMMDDTHHMMSSZ format.
	   coordinate_systems (str): Comma-separated coordinate systems: geo, gm, gse, gsm, sm,
	       geitod, or geij2000. Defaults to 'gse'.
	   resolution_factor (int): Sampling resolution factor of at least 1. Defaults to 1.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Complete decoded SSC spacecraft-location response.
	
	Raises:
	   Error: Raised when input validation, provider retrieval, or response processing fails.
	"""
	provider = SatelliteCenter( )
	return provider.fetch_locations( observatories=observatories, start_time=start_time, end_time=end_time, coordinate_systems=coordinate_systems, resolution_factor=resolution_factor, time=time )

TOOL_SCHEMAS = [
    {
        "name": "satellite_center_fetch_observatories",
        "description": "Retrieve the spacecraft observatory inventory.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "satellite_center_fetch_ground_stations",
        "description": "Retrieve the ground-station inventory.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "satellite_center_fetch_locations",
        "description": "Retrieve spacecraft location data.",
        "parameters": {
            "type": "object",
            "properties": {
                "observatories": {
                    "type": "string",
                    "description": "Nonblank comma-separated SSC identifiers containing letters, digits,"
                },
                "start_time": {
                    "type": "string",
                    "description": "Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before"
                },
                "end_time": {
                    "type": "string",
                    "description": "Ending UTC timestamp in YYYYMMDDTHHMMSSZ format."
                },
                "coordinate_systems": {
                    "type": "string",
                    "description": "Comma-separated coordinate systems: geo, gm, gse, gsm, sm,"
                },
                "resolution_factor": {
                    "type": "integer",
                    "description": "Sampling resolution factor of at least 1. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "observatories",
                "start_time",
                "end_time"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'satellite_center_fetch_observatories': satellite_center_fetch_observatories,
	'satellite_center_fetch_ground_stations': satellite_center_fetch_ground_stations,
	'satellite_center_fetch_locations': satellite_center_fetch_locations,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'satellite_center_fetch_observatories', 'satellite_center_fetch_ground_stations', 'satellite_center_fetch_locations' ]
