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
from .fetchers import OpenScience


def open_science_fetch_dataset( accession: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a dataset by accession.
	
	Purpose:
	   Validate the accession identifier, build the dataset endpoint, and package the retrieved
	   data.
	
	Args:
	   accession (str): Nonblank accession containing letters, digits, underscores, or hyphens.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
	       text.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = OpenScience( )
	return provider.fetch_dataset( accession=accession, time=time )


def open_science_fetch_metadata( query: str, format_value: str='json', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve dataset metadata.
	
	Purpose:
	   Parse the query into parameters, validate and attach the format, and request the
	   metadata endpoint.
	
	Args:
	   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
	       parsed into query parameters.
	   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
	       text.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = OpenScience( )
	return provider.fetch_metadata( query=query, format_value=format_value, time=time )


def open_science_fetch_assays( query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve assay information.
	
	Purpose:
	   Parse the query into parameters, validate and attach the format, and request the assays
	   endpoint.
	
	Args:
	   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
	       parsed into query parameters.
	   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
	       text.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = OpenScience( )
	return provider.fetch_assays( query=query, format_value=format_value, time=time )


def open_science_fetch_data( query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve OSDR data.
	
	Purpose:
	   Parse the query into parameters, validate and attach the format, and request the data
	   endpoint.
	
	Args:
	   query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
	       parsed into query parameters.
	   format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
	       text.
	
	Raises:
	   Error: Raised when input validation, retrieval, or response processing fails.
	"""
	provider = OpenScience( )
	return provider.fetch_data( query=query, format_value=format_value, time=time )

TOOL_SCHEMAS = [
    {
        "name": "open_science_fetch_dataset",
        "description": "Retrieve a dataset by accession.",
        "parameters": {
            "type": "object",
            "properties": {
                "accession": {
                    "type": "string",
                    "description": "Nonblank accession containing letters, digits, underscores, or hyphens."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "accession"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "open_science_fetch_metadata",
        "description": "Retrieve dataset metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank query text or URL-encoded key/value pairs; text containing '=' is"
                },
                "format_value": {
                    "type": "string",
                    "description": "Response format: json, csv, tsv, or browser. Defaults to 'json'."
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
        "name": "open_science_fetch_assays",
        "description": "Retrieve assay information.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank query text or URL-encoded key/value pairs; text containing '=' is"
                },
                "format_value": {
                    "type": "string",
                    "description": "Response format: json, csv, tsv, or browser. Defaults to 'json'."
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
        "name": "open_science_fetch_data",
        "description": "Retrieve OSDR data.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nonblank query text or URL-encoded key/value pairs; text containing '=' is"
                },
                "format_value": {
                    "type": "string",
                    "description": "Response format: json, csv, tsv, or browser. Defaults to 'json'."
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
    }
]

TOOLS = {
	'open_science_fetch_dataset': open_science_fetch_dataset,
	'open_science_fetch_metadata': open_science_fetch_metadata,
	'open_science_fetch_assays': open_science_fetch_assays,
	'open_science_fetch_data': open_science_fetch_data,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'open_science_fetch_dataset', 'open_science_fetch_metadata', 'open_science_fetch_assays', 'open_science_fetch_data' ]
