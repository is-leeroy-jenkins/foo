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
from .fetchers import UnitedNations


def united_nations_fetch_datasets( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve content from the configured UNdata catalog URL.
	
	Purpose:
	   Send a GET request to the download handler without query parameters; decode
	   application/json or text/json responses, otherwise retain response text.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	       response dictionary.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UnitedNations( )
	return provider.fetch_datasets( time=time )


def united_nations_fetch_sdmx_query( query_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve content using an appended UNdata query path.
	
	Purpose:
	   Normalize the relative query path, append it to the configured download-handler URL, and
	   issue a GET request. Decode JSON content or retain response text.
	
	Args:
	   query_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
	       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	       response dictionary.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = UnitedNations( )
	return provider.fetch_sdmx_query( query_path=query_path, time=time )

TOOL_SCHEMAS = [
    {
        "name": "united_nations_fetch_datasets",
        "description": "Retrieve content from the configured UNdata catalog URL.",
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
        "name": "united_nations_fetch_sdmx_query",
        "description": "Retrieve content using an appended UNdata query path.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_path": {
                    "type": "string",
                    "description": "Nonblank relative path; surrounding whitespace and leading slashes are"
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
	'united_nations_fetch_datasets': united_nations_fetch_datasets,
	'united_nations_fetch_sdmx_query': united_nations_fetch_sdmx_query,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'united_nations_fetch_datasets', 'united_nations_fetch_sdmx_query' ]
