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
from .fetchers import GlobalHealthData


def global_health_fetch_indicator_registry( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve the WHO indicator metadata registry.
	
	Purpose:
	   Request the registry webpage with the configured key header when present. Decode JSON
	   when the content type includes application/json; otherwise retain response text under
	   html.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, empty parameters, and decoded JSON or an HTML
	       dictionary.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = GlobalHealthData( )
	return provider.fetch_indicator_registry( time=time )


def global_health_fetch_athena( query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve GHO API data using a relative path.
	
	Purpose:
	   Normalize the query path, attach the requested $format parameter and configured key
	   header when present, and issue a GET request. Decode JSON for application/json
	   responses; otherwise retain response text.
	
	Args:
	   query_path (str): Nonblank relative query path; leading slashes and surrounding
	       whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
	       rejected.
	   fmt (str): Nonblank provider output format passed as $format. Defaults to 'json'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or a text
	       dictionary.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = GlobalHealthData( )
	return provider.fetch_athena( query_path=query_path, fmt=fmt, time=time )

TOOL_SCHEMAS = [
    {
        "name": "global_health_fetch_indicator_registry",
        "description": "Retrieve the WHO indicator metadata registry.",
        "parameters": {
            "type": "object",
            "properties": {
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
        "name": "global_health_fetch_athena",
        "description": "Retrieve GHO API data using a relative path.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_path": {
                    "type": "string",
                    "description": "Nonblank relative query path; leading slashes and surrounding"
                },
                "fmt": {
                    "type": "string",
                    "description": "Nonblank provider output format passed as $format. Defaults to 'json'."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "query_path"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'global_health_fetch_indicator_registry': global_health_fetch_indicator_registry,
	'global_health_fetch_athena': global_health_fetch_athena,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'global_health_fetch_indicator_registry', 'global_health_fetch_athena' ]
