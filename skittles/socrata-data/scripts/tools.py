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
from .fetchers import Socrata


def socrata_data_fetch_metadata( domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve dataset metadata.
	
	Purpose:
	   Normalize the domain and dataset identifier, construct the metadata endpoint, attach the
	   application token if configured, issue a GET request, and decode JSON.
	
	Args:
	   domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
	       dot is required.
	   dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
	       removed.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, empty query parameters, and decoded metadata.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = Socrata( )
	return provider.fetch_metadata( domain=domain, dataset_id=dataset_id, time=time )


def socrata_data_fetch_rows( domain: str, dataset_id: str, select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve dataset rows.
	
	Purpose:
	   Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses,
	   issue a GET request with the configured application token when present, and package the
	   decoded response.
	
	Args:
	   domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
	       dot is required.
	   dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
	       removed.
	   select (str): Optional SoQL selection expression. Defaults to an empty string.
	   where (str): Optional SoQL filtering expression. Defaults to an empty string.
	   order (str): Optional SoQL ordering expression. Defaults to an empty string.
	   group (str): Optional SoQL grouping expression. Defaults to an empty string.
	   limit (int): Requested row limit from 1 through 50000. Defaults to 25.
	   offset (int): Nonnegative row offset. Defaults to 0.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, response URL, submitted parameters, decoded data, and count equal
	       to the list length or zero for non-list payloads.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = Socrata( )
	return provider.fetch_rows( domain=domain, dataset_id=dataset_id, select=select, where=where, order=order, group=group, limit=limit, offset=offset, time=time )

TOOL_SCHEMAS = [
    {
        "name": "socrata_data_fetch_metadata",
        "description": "Retrieve dataset metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "Nonblank portal domain; scheme and surrounding slashes are removed, and a"
                },
                "dataset_id": {
                    "type": "string",
                    "description": "Nonblank dataset identifier; .json and surrounding slashes are"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "domain",
                "dataset_id"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "socrata_data_fetch_rows",
        "description": "Retrieve dataset rows.",
        "parameters": {
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "Nonblank portal domain; scheme and surrounding slashes are removed, and a"
                },
                "dataset_id": {
                    "type": "string",
                    "description": "Nonblank dataset identifier; .json and surrounding slashes are"
                },
                "select": {
                    "type": "string",
                    "description": "Optional SoQL selection expression. Defaults to an empty string."
                },
                "where": {
                    "type": "string",
                    "description": "Optional SoQL filtering expression. Defaults to an empty string."
                },
                "order": {
                    "type": "string",
                    "description": "Optional SoQL ordering expression. Defaults to an empty string."
                },
                "group": {
                    "type": "string",
                    "description": "Optional SoQL grouping expression. Defaults to an empty string."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested row limit from 1 through 50000. Defaults to 25."
                },
                "offset": {
                    "type": "integer",
                    "description": "Nonnegative row offset. Defaults to 0."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "domain",
                "dataset_id"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'socrata_data_fetch_metadata': socrata_data_fetch_metadata,
	'socrata_data_fetch_rows': socrata_data_fetch_rows,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'socrata_data_fetch_metadata', 'socrata_data_fetch_rows' ]
