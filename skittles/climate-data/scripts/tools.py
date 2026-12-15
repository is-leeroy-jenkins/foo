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
from .fetchers import ClimateData


def climate_data_fetch_datasets( keyword: str='', start_date: str='', end_date: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search NCEI climate datasets.
	
	Purpose:
	   Validate integer paging and optional ISO date filters, query the datasets search path
	   with keyword and date parameters, and package shaped metadata.
	
	Args:
	   keyword (str): Optional dataset-search keyword. Defaults to an empty string.
	   start_date (str): ISO 8601 start date or datetime. Defaults to an empty string.
	   end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
	       supplied; both must consistently include or omit timezone information. Defaults to
	       an empty string.
	   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	       25.
	   offset (int): Integer offset from 0 through 10000; booleans are rejected. Defaults to 0.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = ClimateData( )
	return provider.fetch_datasets( keyword=keyword, start_date=start_date, end_date=end_date, limit=limit, offset=offset, time=time )


def climate_data_fetch_data( dataset: str, start_date: str, end_date: str, stations: str='', data_types: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve NCEI climate observations.
	
	Purpose:
	   Validate dataset and required date range, attach optional station and data-type
	   selectors and limit, request JSON, and package shaped data.
	
	Args:
	   dataset (str): Nonblank dataset identifier.
	   start_date (str): ISO 8601 start date or datetime.
	   end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
	       supplied; both must consistently include or omit timezone information.
	   stations (str): Optional provider station selection. Defaults to an empty string.
	   data_types (str): Optional provider data-type selection. Defaults to an empty string.
	   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	       25.
	   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	       Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	       provider data.
	
	Raises:
	   Error: Raised when argument validation, retrieval, or response processing fails.
	"""
	provider = ClimateData( )
	return provider.fetch_data( dataset=dataset, start_date=start_date, end_date=end_date, stations=stations, data_types=data_types, limit=limit, time=time )

TOOL_SCHEMAS = [
    {
        "name": "climate_data_fetch_datasets",
        "description": "Search NCEI climate datasets.",
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "Optional dataset-search keyword. Defaults to an empty string."
                },
                "start_date": {
                    "type": "string",
                    "description": "ISO 8601 start date or datetime. Defaults to an empty string."
                },
                "end_date": {
                    "type": "string",
                    "description": "ISO 8601 end date or datetime, no earlier than the start when both are"
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer record limit from 1 through 500; booleans are rejected. Defaults to"
                },
                "offset": {
                    "type": "integer",
                    "description": "Integer offset from 0 through 10000; booleans are rejected. Defaults to 0."
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "climate_data_fetch_data",
        "description": "Retrieve NCEI climate observations.",
        "parameters": {
            "type": "object",
            "properties": {
                "dataset": {
                    "type": "string",
                    "description": "Nonblank dataset identifier."
                },
                "start_date": {
                    "type": "string",
                    "description": "ISO 8601 start date or datetime."
                },
                "end_date": {
                    "type": "string",
                    "description": "ISO 8601 end date or datetime, no earlier than the start when both are"
                },
                "stations": {
                    "type": "string",
                    "description": "Optional provider station selection. Defaults to an empty string."
                },
                "data_types": {
                    "type": "string",
                    "description": "Optional provider data-type selection. Defaults to an empty string."
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer record limit from 1 through 500; booleans are rejected. Defaults to"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP request timeout in seconds; booleans are rejected."
                }
            },
            "required": [
                "dataset",
                "start_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'climate_data_fetch_datasets': climate_data_fetch_datasets,
	'climate_data_fetch_data': climate_data_fetch_data,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'climate_data_fetch_datasets', 'climate_data_fetch_data' ]
