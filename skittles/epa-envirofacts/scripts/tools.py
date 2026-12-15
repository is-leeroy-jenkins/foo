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
from .fetchers import EnviroFacts


def epa_envirofacts_fetch_table( table_name: str, state_code: str='', facility_name: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a supported Envirofacts table.
	
	Purpose:
	   Build the encoded table path, retain descriptive filter parameters, retrieve records,
	   and shape and summarize the result.
	
	Args:
	   table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
	       uppercased.
	   state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
	       to an empty string.
	   facility_name (str): Optional facility-name filter. Defaults to an empty string.
	   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	       25.
	   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	       20.
	
	Returns:
	   Dict[str, Any]: Mode, table name, URL, descriptive parameters, summary, shaped rows, and
	       raw record list.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = EnviroFacts( )
	return provider.fetch_table( table_name=table_name, state_code=state_code, facility_name=facility_name, limit=limit, time=time )

TOOL_SCHEMAS = [
    {
        "name": "epa_envirofacts_fetch_table",
        "description": "Retrieve a supported Envirofacts table.",
        "parameters": {
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and"
                },
                "state_code": {
                    "type": "string",
                    "description": "Optional two-letter alphabetic code, trimmed and uppercased. Defaults"
                },
                "facility_name": {
                    "type": "string",
                    "description": "Optional facility-name filter. Defaults to an empty string."
                },
                "limit": {
                    "type": "integer",
                    "description": "Integer record limit from 1 through 500; booleans are rejected. Defaults to"
                },
                "time": {
                    "type": "integer",
                    "description": "Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to"
                }
            },
            "required": [
                "table_name"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'epa_envirofacts_fetch_table': epa_envirofacts_fetch_table,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'epa_envirofacts_fetch_table' ]
