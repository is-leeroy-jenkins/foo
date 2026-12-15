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
from .fetchers import CensusData


def us_census_fetch_variables( year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve Census variable metadata.
	
	Purpose:
	   Validate vintage and dataset path, request variables.json without an API key, and reject
	   non-object or error-bearing JSON.
	
	Args:
	   year (str): Four-digit Census dataset vintage.
	   dataset (str): Dataset path containing slash-separated segments of letters, digits,
	       underscores, or hyphens.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters excluding the key, and decoded variable metadata.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = CensusData( )
	return provider.fetch_variables( year=year, dataset=dataset, time=time )


def us_census_fetch_data( year: str, dataset: str, fields: str, geography_for: str='', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve Census geographic data.
	
	Purpose:
	   Validate dataset identifiers, parse predicates and variables, require target geography,
	   and attach optional parent geography and configured API key. Require a JSON table with a
	   list header row and shape its records.
	
	Args:
	   year (str): Four-digit Census dataset vintage.
	   dataset (str): Dataset path containing slash-separated segments of letters, digits,
	       underscores, or hyphens.
	   fields (str): Nonblank comma-separated Census variable names.
	   geography_for (str): Required Census geography selector for the 'for' parameter.
	   geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
	       to an empty string.
	   predicates (str): Optional newline-separated key=value filters. Defaults to an empty
	       string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, URL, parameters excluding the key, shaped columns and records, and
	       raw tabular response.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = CensusData( )
	return provider.fetch_data( year=year, dataset=dataset, fields=fields, geography_for=geography_for, geography_in=geography_in, predicates=predicates, time=time )

TOOL_SCHEMAS = [
    {
        "name": "us_census_fetch_variables",
        "description": "Retrieve Census variable metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "string",
                    "description": "Four-digit Census dataset vintage."
                },
                "dataset": {
                    "type": "string",
                    "description": "Dataset path containing slash-separated segments of letters, digits,"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "year",
                "dataset"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_census_fetch_data",
        "description": "Retrieve Census geographic data.",
        "parameters": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "string",
                    "description": "Four-digit Census dataset vintage."
                },
                "dataset": {
                    "type": "string",
                    "description": "Dataset path containing slash-separated segments of letters, digits,"
                },
                "fields": {
                    "type": "string",
                    "description": "Nonblank comma-separated Census variable names."
                },
                "geography_for": {
                    "type": "string",
                    "description": "Required Census geography selector for the 'for' parameter."
                },
                "geography_in": {
                    "type": "string",
                    "description": "Optional parent geography selector for the 'in' parameter. Defaults"
                },
                "predicates": {
                    "type": "string",
                    "description": "Optional newline-separated key=value filters. Defaults to an empty"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "year",
                "dataset",
                "fields"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'us_census_fetch_variables': us_census_fetch_variables,
	'us_census_fetch_data': us_census_fetch_data,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'us_census_fetch_variables', 'us_census_fetch_data' ]
