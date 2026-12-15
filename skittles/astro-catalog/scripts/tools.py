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
from .fetchers import AstroCatalog


def astro_catalog_fetch_object( name: str, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
	"""Query an astronomical object by name.
	
	Purpose:
	   Encode the object name, reject unsupported legacy quantity and attribute paths, parse
	   provider options, and delegate to request.
	
	Args:
	   name (str): Nonblank astronomical object name or identifier.
	   quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
	       string.
	   attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
	       rejected. Defaults to an empty string.
	   arguments (str): Comma- or newline-separated provider options, such as provider,
	       catalog, and row_limit. Defaults to an empty string.
	   data_format (str): json, csv, or tsv. Defaults to 'json'.
	   time (int): Request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
	       and formatted_tables for CSV or TSV output.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = AstroCatalog( )
	return provider.fetch_object( name=name, quantity=quantity, attributes=attributes, arguments=arguments, data_format=data_format, time=time )


def astro_catalog_cone_search( ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
	"""Query an astronomical coordinate cone.
	
	Purpose:
	   Validate coordinates, radius and format, reject unsupported legacy paths, and delegate
	   to request using the catalog route.
	
	Args:
	   ra (str): Nonblank right ascension interpreted in degrees.
	   dec (str): Nonblank declination interpreted in degrees.
	   radius (int): Positive cone radius in arcminutes. Defaults to 2.
	   quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
	       string.
	   attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
	       rejected. Defaults to an empty string.
	   arguments (str): Comma- or newline-separated provider options, such as provider,
	       catalog, and row_limit. Defaults to an empty string.
	   data_format (str): json, csv, or tsv. Defaults to 'json'.
	   time (int): Request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
	       and formatted_tables for CSV or TSV output.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = AstroCatalog( )
	return provider.cone_search( ra=ra, dec=dec, radius=radius, quantity=quantity, attributes=attributes, arguments=arguments, data_format=data_format, time=time )

TOOL_SCHEMAS = [
    {
        "name": "astro_catalog_fetch_object",
        "description": "Query an astronomical object by name.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Nonblank astronomical object name or identifier."
                },
                "quantity": {
                    "type": "string",
                    "description": "Legacy quantity path; nonblank content is rejected. Defaults to an empty"
                },
                "attributes": {
                    "type": "string",
                    "description": "Legacy comma-separated attribute path; nonblank parsed content is"
                },
                "arguments": {
                    "type": "string",
                    "description": "Comma- or newline-separated provider options, such as provider,"
                },
                "data_format": {
                    "type": "string",
                    "description": "json, csv, or tsv. Defaults to 'json'."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "name"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "astro_catalog_cone_search",
        "description": "Query an astronomical coordinate cone.",
        "parameters": {
            "type": "object",
            "properties": {
                "ra": {
                    "type": "string",
                    "description": "Nonblank right ascension interpreted in degrees."
                },
                "dec": {
                    "type": "string",
                    "description": "Nonblank declination interpreted in degrees."
                },
                "radius": {
                    "type": "integer",
                    "description": "Positive cone radius in arcminutes. Defaults to 2."
                },
                "quantity": {
                    "type": "string",
                    "description": "Legacy quantity path; nonblank content is rejected. Defaults to an empty"
                },
                "attributes": {
                    "type": "string",
                    "description": "Legacy comma-separated attribute path; nonblank parsed content is"
                },
                "arguments": {
                    "type": "string",
                    "description": "Comma- or newline-separated provider options, such as provider,"
                },
                "data_format": {
                    "type": "string",
                    "description": "json, csv, or tsv. Defaults to 'json'."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "ra",
                "dec"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'astro_catalog_fetch_object': astro_catalog_fetch_object,
	'astro_catalog_cone_search': astro_catalog_cone_search,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'astro_catalog_fetch_object', 'astro_catalog_cone_search' ]
