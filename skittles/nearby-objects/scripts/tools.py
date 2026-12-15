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
from .fetchers import NearbyObjects


def nearby_objects_fetch_close_approaches( start_date: str, end_date: str, dist_max: str='10LD', body: str='Earth', sort: str='date', limit: int=20, time: int=20 ) -> Dict[ str, Any ]:
	"""Retrieve small-body close approaches.
	
	Purpose:
	   Validate dates, record limit, distance expression and sort field, then query cad.api and
	   package its tabular response.
	
	Args:
	   start_date (str): Start date parsed as YYYY-MM-DD.
	   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
	   dist_max (str): Maximum distance with numeric magnitude and LD, au, AU, km, or KM
	       suffix. Defaults to '10LD'.
	   body (str): Close-approach body filter. Defaults to 'Earth'.
	   sort (str): date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests
	       descending order. Defaults to 'date'.
	   limit (int): Positive requested record count. Defaults to 20.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = NearbyObjects( )
	return provider.fetch_close_approaches( start_date=start_date, end_date=end_date, dist_max=dist_max, body=body, sort=sort, limit=limit, time=time )


def nearby_objects_fetch_object_lookup( query: str, query_type: str='sstr', include_physical: bool = True, include_close_approaches: bool=True, ca_body: str='Earth', include_discovery: bool = True, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve small-body object details.
	
	Purpose:
	   Validate the search selector, assemble optional physical, close-approach and discovery
	   flags, and query sbdb.api.
	
	Args:
	   query (str): Nonblank object search value.
	   query_type (str): Search selector: sstr, spk, or des. Defaults to 'sstr'.
	   include_physical (bool): Include physical parameters. Defaults to True.
	   include_close_approaches (bool): Include close-approach data. Defaults to True.
	   ca_body (str): Body filter for included close approaches. Defaults to 'Earth'.
	   include_discovery (bool): Include discovery data. Defaults to True.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = NearbyObjects( )
	return provider.fetch_object_lookup( query=query, query_type=query_type, include_physical=include_physical, include_close_approaches=include_close_approaches, ca_body=ca_body, include_discovery=include_discovery, time=time )


def nearby_objects_fetch_nhats_summary( dv: float=6.0, dur: int=360, stay: int=8, launch: str = '2020-2045', h: float=26.0, occ: int=7, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve human-accessible target summaries.
	
	Purpose:
	   Validate mission and magnitude filters and orbit condition code, then request NHATS
	   summary data.
	
	Args:
	   dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
	       Defaults to 6.0.
	   dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
	       360.
	   stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
	   launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
	       2020-2045. Defaults to '2020-2045'.
	   h (float): Absolute magnitude threshold; accepted whole-number values 16 through 30.
	       Defaults to 26.0.
	   occ (int): Orbit condition code from 0 through 8. Defaults to 7.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = NearbyObjects( )
	return provider.fetch_nhats_summary( dv=dv, dur=dur, stay=stay, launch=launch, h=h, occ=occ, time=time )


def nearby_objects_fetch_nhats_object( designation: str, dv: float=6.0, dur: int=360, stay: int = 8, launch: str='2020-2045', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve accessibility data for a designated object.
	
	Purpose:
	   Validate the object designation and mission filters and request individual NHATS data.
	
	Args:
	   designation (str): Nonblank small-body designation.
	   dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
	       Defaults to 6.0.
	   dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
	       360.
	   stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
	   launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
	       2020-2045. Defaults to '2020-2045'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = NearbyObjects( )
	return provider.fetch_nhats_object( designation=designation, dv=dv, dur=dur, stay=stay, launch=launch, time=time )


def nearby_objects_fetch_fireballs( date_min: str='', limit: int=20, time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve fireball observations.
	
	Purpose:
	   Validate the record limit and optional minimum date, then query fireball.api and package
	   its tabular response.
	
	Args:
	   date_min (str): Optional earliest date parsed as YYYY-MM-DD. Defaults to an empty
	       string.
	   limit (int): Positive requested record count. Defaults to 20.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = NearbyObjects( )
	return provider.fetch_fireballs( date_min=date_min, limit=limit, time=time )

TOOL_SCHEMAS = [
    {
        "name": "nearby_objects_fetch_close_approaches",
        "description": "Retrieve small-body close approaches.",
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Start date parsed as YYYY-MM-DD."
                },
                "end_date": {
                    "type": "string",
                    "description": "End date parsed as YYYY-MM-DD, on or after start_date."
                },
                "dist_max": {
                    "type": "string",
                    "description": "Maximum distance with numeric magnitude and LD, au, AU, km, or KM"
                },
                "body": {
                    "type": "string",
                    "description": "Close-approach body filter. Defaults to 'Earth'."
                },
                "sort": {
                    "type": "string",
                    "description": "date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests"
                },
                "limit": {
                    "type": "integer",
                    "description": "Positive requested record count. Defaults to 20."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "start_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "nearby_objects_fetch_object_lookup",
        "description": "Retrieve small-body object details.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank object search value."
                },
                "query_type": {
                    "type": "string",
                    "description": "Search selector: sstr, spk, or des. Defaults to 'sstr'."
                },
                "include_physical": {
                    "type": "boolean",
                    "description": "Include physical parameters. Defaults to True."
                },
                "include_close_approaches": {
                    "type": "boolean",
                    "description": "Include close-approach data. Defaults to True."
                },
                "ca_body": {
                    "type": "string",
                    "description": "Body filter for included close approaches. Defaults to 'Earth'."
                },
                "include_discovery": {
                    "type": "boolean",
                    "description": "Include discovery data. Defaults to True."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "query"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "nearby_objects_fetch_nhats_summary",
        "description": "Retrieve human-accessible target summaries.",
        "parameters": {
            "type": "object",
            "properties": {
                "dv": {
                    "type": "number",
                    "description": "Delta-v threshold in km/s; accepted whole-number values 4 through 12."
                },
                "dur": {
                    "type": "integer",
                    "description": "Mission duration in days, 60 through 450 in 30-day increments. Defaults to"
                },
                "stay": {
                    "type": "integer",
                    "description": "Stay duration in days: 8, 16, 24, or 32. Defaults to 8."
                },
                "launch": {
                    "type": "string",
                    "description": "Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or"
                },
                "h": {
                    "type": "number",
                    "description": "Absolute magnitude threshold; accepted whole-number values 16 through 30."
                },
                "occ": {
                    "type": "integer",
                    "description": "Orbit condition code from 0 through 8. Defaults to 7."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "nearby_objects_fetch_nhats_object",
        "description": "Retrieve accessibility data for a designated object.",
        "parameters": {
            "type": "object",
            "properties": {
                "designation": {
                    "type": "string",
                    "description": "Nonblank small-body designation."
                },
                "dv": {
                    "type": "number",
                    "description": "Delta-v threshold in km/s; accepted whole-number values 4 through 12."
                },
                "dur": {
                    "type": "integer",
                    "description": "Mission duration in days, 60 through 450 in 30-day increments. Defaults to"
                },
                "stay": {
                    "type": "integer",
                    "description": "Stay duration in days: 8, 16, 24, or 32. Defaults to 8."
                },
                "launch": {
                    "type": "string",
                    "description": "Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "designation"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "nearby_objects_fetch_fireballs",
        "description": "Retrieve fireball observations.",
        "parameters": {
            "type": "object",
            "properties": {
                "date_min": {
                    "type": "string",
                    "description": "Optional earliest date parsed as YYYY-MM-DD. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Positive requested record count. Defaults to 20."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'nearby_objects_fetch_close_approaches': nearby_objects_fetch_close_approaches,
	'nearby_objects_fetch_object_lookup': nearby_objects_fetch_object_lookup,
	'nearby_objects_fetch_nhats_summary': nearby_objects_fetch_nhats_summary,
	'nearby_objects_fetch_nhats_object': nearby_objects_fetch_nhats_object,
	'nearby_objects_fetch_fireballs': nearby_objects_fetch_fireballs,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'nearby_objects_fetch_close_approaches', 'nearby_objects_fetch_object_lookup', 'nearby_objects_fetch_nhats_summary', 'nearby_objects_fetch_nhats_object', 'nearby_objects_fetch_fireballs' ]
