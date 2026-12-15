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
from .fetchers import Grokipedia


def grokipedia_fetch_search( query: str, limit: int=12, offset: int=0 ) -> Dict[ str, Any ] | None:
	"""Search Grokipedia pages.
	
	Purpose:
	   Validate required search arguments, instantiate GrokipediaClient without explicit
	   credentials, invoke search, and package its response.
	
	Args:
	   query (str): Nonblank Grokipedia search text.
	   limit (int): Requested search result count. Defaults to 12.
	   offset (int): Search result offset. Defaults to 0.
	
	Returns:
	   Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
	       configuration indicator, and client response.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Grokipedia( )
	return provider.fetch_search( query=query, limit=limit, offset=offset )


def grokipedia_fetch_page( page: str, include_content: bool=True ) -> Dict[ str, Any ] | None:
	"""Retrieve a Grokipedia page.
	
	Purpose:
	   Validate the page and content flag, instantiate GrokipediaClient without explicit
	   credentials, invoke get_page, and package its response.
	
	Args:
	   page (str): Nonblank page identifier passed to get_page.
	   include_content (bool): Request page content. Defaults to True.
	
	Returns:
	   Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
	       configuration indicator, and client response.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Grokipedia( )
	return provider.fetch_page( page=page, include_content=include_content )

TOOL_SCHEMAS = [
    {
        "name": "grokipedia_fetch_search",
        "description": "Search Grokipedia pages.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank Grokipedia search text."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested search result count. Defaults to 12."
                },
                "offset": {
                    "type": "integer",
                    "description": "Search result offset. Defaults to 0."
                }
            },
            "required": [
                "query"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "grokipedia_fetch_page",
        "description": "Retrieve a Grokipedia page.",
        "parameters": {
            "type": "object",
            "properties": {
                "page": {
                    "type": "string",
                    "description": "Nonblank page identifier passed to get_page."
                },
                "include_content": {
                    "type": "boolean",
                    "description": "Request page content. Defaults to True."
                }
            },
            "required": [
                "page"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'grokipedia_fetch_search': grokipedia_fetch_search,
	'grokipedia_fetch_page': grokipedia_fetch_page,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'grokipedia_fetch_search', 'grokipedia_fetch_page' ]
