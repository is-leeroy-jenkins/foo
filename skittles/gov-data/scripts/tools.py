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
from .fetchers import GovData


def gov_data_fetch_search( query: str, page_size: int=10, offset_mark: str='*', sort_field: str = 'score', sort_order: str='DESC', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search GovInfo publications.
	
	Purpose:
	   Validate query, paging and sorting options, submit a JSON POST to the search endpoint,
	   and package the decoded response.
	
	Args:
	   query (str): Nonblank GovInfo search expression.
	   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
	   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
	   sort_field (str): score or lastModified. Defaults to 'score'.
	   sort_order (str): ASC or DESC. Defaults to 'DESC'.
	   time (int): Request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
	       and decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = GovData( )
	return provider.fetch_search( query=query, page_size=page_size, offset_mark=offset_mark, sort_field=sort_field, sort_order=sort_order, time=time )


def gov_data_fetch_package_summary( package_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a GovInfo package summary.
	
	Purpose:
	   Request the package summary endpoint by package identifier and package its decoded
	   response.
	
	Args:
	   package_id (str): Nonblank GovInfo package identifier.
	   time (int): Request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
	       and decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = GovData( )
	return provider.fetch_package_summary( package_id=package_id, time=time )


def gov_data_fetch_collection( collection: str, start_date: str, page_size: int=10, offset_mark: str='*', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve GovInfo collection packages.
	
	Purpose:
	   Build the collection endpoint using the collection code and start-date path value,
	   attach pagination parameters, and package the decoded response.
	
	Args:
	   collection (str): Nonblank collection code.
	   start_date (str): Nonblank start-date path value passed to GovInfo.
	   page_size (int): Requested page size from 1 through 1000. Defaults to 10.
	   offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
	   time (int): Request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
	       and decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = GovData( )
	return provider.fetch_collection( collection=collection, start_date=start_date, page_size=page_size, offset_mark=offset_mark, time=time )

TOOL_SCHEMAS = [
    {
        "name": "gov_data_fetch_search",
        "description": "Search GovInfo publications.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank GovInfo search expression."
                },
                "page_size": {
                    "type": "integer",
                    "description": "Requested page size from 1 through 1000. Defaults to 10."
                },
                "offset_mark": {
                    "type": "string",
                    "description": "Nonblank pagination cursor. Defaults to '*'."
                },
                "sort_field": {
                    "type": "string",
                    "description": "score or lastModified. Defaults to 'score'."
                },
                "sort_order": {
                    "type": "string",
                    "description": "ASC or DESC. Defaults to 'DESC'."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "query"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "gov_data_fetch_package_summary",
        "description": "Retrieve a GovInfo package summary.",
        "parameters": {
            "type": "object",
            "properties": {
                "package_id": {
                    "type": "string",
                    "description": "Nonblank GovInfo package identifier."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "package_id"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "gov_data_fetch_collection",
        "description": "Retrieve GovInfo collection packages.",
        "parameters": {
            "type": "object",
            "properties": {
                "collection": {
                    "type": "string",
                    "description": "Nonblank collection code."
                },
                "start_date": {
                    "type": "string",
                    "description": "Nonblank start-date path value passed to GovInfo."
                },
                "page_size": {
                    "type": "integer",
                    "description": "Requested page size from 1 through 1000. Defaults to 10."
                },
                "offset_mark": {
                    "type": "string",
                    "description": "Nonblank pagination cursor. Defaults to '*'."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "collection",
                "start_date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'gov_data_fetch_search': gov_data_fetch_search,
	'gov_data_fetch_package_summary': gov_data_fetch_package_summary,
	'gov_data_fetch_collection': gov_data_fetch_collection,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'gov_data_fetch_search', 'gov_data_fetch_package_summary', 'gov_data_fetch_collection' ]
