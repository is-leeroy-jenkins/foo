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
from .fetchers import Wonder


def wonder_fetch_template( dataset_id: str='D76' ) -> Dict[ str, Any ] | None:
	"""Package a local CDC WONDER request template.
	
	Purpose:
	   Build the dataset URL, generate the XML template, and package it with notes about POST
	   submission. No metadata is retrieved from the provider.
	
	Args:
	   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
	       digits. Defaults to 'D76'.
	
	Returns:
	   Dict[str, Any]: Template mode, endpoint URL, dataset identifier, generated XML, and
	       submission notes.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = Wonder( )
	return provider.fetch_template( dataset_id=dataset_id )


def wonder_submit_query( dataset_id: str, request_xml: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Submit a CDC WONDER XML query.
	
	Purpose:
	   Validate the dataset and nonblank XML, POST form data with acceptance of data-use
	   restrictions set to true, and retain the raw response text without parsing XML.
	
	Args:
	   dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
	       digits.
	   request_xml (str): Nonblank XML request body supplied by the caller.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Query mode, endpoint URL, dataset identifier and acceptance indicator,
	       and raw response text under data.xml.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = Wonder( )
	return provider.submit_query( dataset_id=dataset_id, request_xml=request_xml, time=time )

TOOL_SCHEMAS = [
    {
        "name": "wonder_fetch_template",
        "description": "Package a local CDC WONDER request template.",
        "parameters": {
            "type": "object",
            "properties": {
                "dataset_id": {
                    "type": "string",
                    "description": "CDC WONDER identifier matching uppercase D followed by one to four"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "wonder_submit_query",
        "description": "Submit a CDC WONDER XML query.",
        "parameters": {
            "type": "object",
            "properties": {
                "dataset_id": {
                    "type": "string",
                    "description": "CDC WONDER identifier matching uppercase D followed by one to four"
                },
                "request_xml": {
                    "type": "string",
                    "description": "Nonblank XML request body supplied by the caller."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "dataset_id",
                "request_xml"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'wonder_fetch_template': wonder_fetch_template,
	'wonder_submit_query': wonder_submit_query,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'wonder_fetch_template', 'wonder_submit_query' ]
