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
from .fetchers import OpenAQ


def open_aq_fetch_countries( providers_id: str='', parameters_id: str='', limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve OpenAQ country resources.
	
	Purpose:
	   Validate pagination, attach optional provider and parameter filters, request countries
	   and shape resource metadata.
	
	Args:
	   providers_id (str): Optional provider identifier filter text. Defaults to an empty
	       string.
	   parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
	       string.
	   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
	       100.
	   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_countries( providers_id=providers_id, parameters_id=parameters_id, limit=limit, page=page, time=time )


def open_aq_fetch_providers( limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve OpenAQ providers.
	
	Purpose:
	   Validate page size and page number, request the providers endpoint, and shape resource
	   metadata.
	
	Args:
	   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
	       100.
	   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_providers( limit=limit, page=page, time=time )


def open_aq_fetch_parameters( limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve OpenAQ parameters.
	
	Purpose:
	   Validate page size and page number, request the parameters endpoint, and shape resource
	   metadata.
	
	Args:
	   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
	       100.
	   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_parameters( limit=limit, page=page, time=time )


def open_aq_fetch_parameter_latest( parameter_id: int, limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve latest measurements by parameter.
	
	Purpose:
	   Validate parameter identifier and pagination, request its latest endpoint, shape
	   measurement records, and retain descriptive parameter metadata.
	
	Args:
	   parameter_id (int): Positive integer parameter identifier.
	   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
	       100.
	   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_parameter_latest( parameter_id=parameter_id, limit=limit, page=page, time=time )


def open_aq_fetch_locations( country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str='', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve OpenAQ monitoring locations.
	
	Purpose:
	   Validate optional country identifier, coordinate pair, radius and pagination, attach
	   optional provider and parameter filters, and shape location results. Radius is submitted
	   even when coordinates are omitted.
	
	Args:
	   country_id (int | None): Optional positive integer country identifier. Defaults to None.
	   coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
	       from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
	       empty string.
	   radius (int): Integer search radius from 1 through 100000; booleans are rejected.
	       Defaults to 25000.
	   providers_id (str): Optional provider identifier filter text. Defaults to an empty
	       string.
	   parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
	       string.
	   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
	       25.
	   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_locations( country_id=country_id, coordinates=coordinates, radius=radius, providers_id=providers_id, parameters_id=parameters_id, limit=limit, page=page, time=time )


def open_aq_fetch_latest( location_id: int, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve latest measurements by location.
	
	Purpose:
	   Validate the location identifier, request its latest endpoint without pagination
	   arguments, and shape measurement records.
	
	Args:
	   location_id (int): Positive integer location identifier.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = OpenAQ( )
	return provider.fetch_latest( location_id=location_id, time=time )

TOOL_SCHEMAS = [
    {
        "name": "open_aq_fetch_countries",
        "description": "Retrieve OpenAQ country resources.",
        "parameters": {
            "type": "object",
            "properties": {
                "providers_id": {
                    "type": "string",
                    "description": "Optional provider identifier filter text. Defaults to an empty"
                },
                "parameters_id": {
                    "type": "string",
                    "description": "Optional parameter identifier filter text. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer page size from 1 through 1000; booleans are rejected. Defaults to"
                },
                "page": {
                    "type": "integer",
                    "description": "Positive integer page number; booleans are rejected. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "open_aq_fetch_providers",
        "description": "Retrieve OpenAQ providers.",
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Integer page size from 1 through 1000; booleans are rejected. Defaults to"
                },
                "page": {
                    "type": "integer",
                    "description": "Positive integer page number; booleans are rejected. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "open_aq_fetch_parameters",
        "description": "Retrieve OpenAQ parameters.",
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Integer page size from 1 through 1000; booleans are rejected. Defaults to"
                },
                "page": {
                    "type": "integer",
                    "description": "Positive integer page number; booleans are rejected. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "open_aq_fetch_parameter_latest",
        "description": "Retrieve latest measurements by parameter.",
        "parameters": {
            "type": "object",
            "properties": {
                "parameter_id": {
                    "type": "integer",
                    "description": "Positive integer parameter identifier."
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer page size from 1 through 1000; booleans are rejected. Defaults to"
                },
                "page": {
                    "type": "integer",
                    "description": "Positive integer page number; booleans are rejected. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "parameter_id"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_aq_fetch_locations",
        "description": "Retrieve OpenAQ monitoring locations.",
        "parameters": {
            "type": "object",
            "properties": {
                "country_id": {
                    "anyOf": [
                        {
                            "type": "integer"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Optional positive integer country identifier. Defaults to None."
                },
                "coordinates": {
                    "type": "string",
                    "description": "Optional comma-separated latitude,longitude pair; finite latitude"
                },
                "radius": {
                    "type": "integer",
                    "description": "Integer search radius from 1 through 100000; booleans are rejected."
                },
                "providers_id": {
                    "type": "string",
                    "description": "Optional provider identifier filter text. Defaults to an empty"
                },
                "parameters_id": {
                    "type": "string",
                    "description": "Optional parameter identifier filter text. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer page size from 1 through 1000; booleans are rejected. Defaults to"
                },
                "page": {
                    "type": "integer",
                    "description": "Positive integer page number; booleans are rejected. Defaults to 1."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "open_aq_fetch_latest",
        "description": "Retrieve latest measurements by location.",
        "parameters": {
            "type": "object",
            "properties": {
                "location_id": {
                    "type": "integer",
                    "description": "Positive integer location identifier."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "location_id"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'open_aq_fetch_countries': open_aq_fetch_countries,
	'open_aq_fetch_providers': open_aq_fetch_providers,
	'open_aq_fetch_parameters': open_aq_fetch_parameters,
	'open_aq_fetch_parameter_latest': open_aq_fetch_parameter_latest,
	'open_aq_fetch_locations': open_aq_fetch_locations,
	'open_aq_fetch_latest': open_aq_fetch_latest,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'open_aq_fetch_countries', 'open_aq_fetch_providers', 'open_aq_fetch_parameters', 'open_aq_fetch_parameter_latest', 'open_aq_fetch_locations', 'open_aq_fetch_latest' ]
