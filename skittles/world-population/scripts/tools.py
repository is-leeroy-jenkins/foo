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
from .fetchers import WorldPopulation


def world_population_fetch_catalog( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve WorldPop REST catalog content.
	
	Purpose:
	   Request the REST base URL without query parameters and decode JSON or retain the
	   response under html.
	
	Args:
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	       response dictionary.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = WorldPopulation( )
	return provider.fetch_catalog( time=time )


def world_population_search_catalog( query: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search the configured WorldPop catalog.
	
	Purpose:
	   Validate nonblank search text and pagination, request the REST search path with q, page,
	   and page_size, and decode JSON or retain text.
	
	Args:
	   query (str): Nonblank catalog search text. Defaults to an empty string, which must be
	       replaced.
	   page (int): One-based page number. Defaults to 1.
	   page_size (int): Page size from 1 through 500. Defaults to 25.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	       response dictionary.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = WorldPopulation( )
	return provider.search_catalog( query=query, page=page, page_size=page_size, time=time )


def world_population_fetch_raster_metadata( asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve content for a relative raster asset path.
	
	Purpose:
	   Normalize the asset path, append it to the REST base URL, and request JSON or textual
	   metadata.
	
	Args:
	   asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
	       removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	       response dictionary.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = WorldPopulation( )
	return provider.fetch_raster_metadata( asset_path=asset_path, time=time )

TOOL_SCHEMAS = [
    {
        "name": "world_population_fetch_catalog",
        "description": "Retrieve WorldPop REST catalog content.",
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
        "name": "world_population_search_catalog",
        "description": "Search the configured WorldPop catalog.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank catalog search text. Defaults to an empty string, which must be"
                },
                "page": {
                    "type": "integer",
                    "description": "One-based page number. Defaults to 1."
                },
                "page_size": {
                    "type": "integer",
                    "description": "Page size from 1 through 500. Defaults to 25."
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
        "name": "world_population_fetch_raster_metadata",
        "description": "Retrieve content for a relative raster asset path.",
        "parameters": {
            "type": "object",
            "properties": {
                "asset_path": {
                    "type": "string",
                    "description": "Nonblank relative path; surrounding whitespace and leading slashes are"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "asset_path"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'world_population_fetch_catalog': world_population_fetch_catalog,
	'world_population_search_catalog': world_population_search_catalog,
	'world_population_fetch_raster_metadata': world_population_fetch_raster_metadata,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'world_population_fetch_catalog', 'world_population_search_catalog', 'world_population_fetch_raster_metadata' ]
