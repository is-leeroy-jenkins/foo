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
from .fetchers import InternetArchive


def internet_archive_fetch( keywords: str, fields: List[ str ] | None = None, rows: int=10, page: int=1, sort: str='downloads desc', media_type: str='', collection: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search Internet Archive metadata.
	
	Purpose:
	   Validate paging, select default or caller-supplied fields, construct the search
	   expression, request JSON, and return it with operation metadata.
	
	Args:
	   keywords (str): Nonblank Internet Archive search expression.
	   fields (List[str] | None): Nonempty list of metadata fields; defaults to None to use
	       instance defaults.
	   rows (int): Records per page from 1 through 100. Defaults to 10.
	   page (int): One-based page number of at least 1. Defaults to 1.
	   sort (str): Provider sort expression. Defaults to 'downloads desc'.
	   media_type (str): Optional media-type filter. Defaults to an empty string.
	   collection (str): Optional collection filter. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Advanced-search mode, endpoint URL, request parameters, and decoded JSON
	       data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = InternetArchive( )
	return provider.fetch( keywords=keywords, fields=fields, rows=rows, page=page, sort=sort, media_type=media_type, collection=collection, time=time )

TOOL_SCHEMAS = [
    {
        "name": "internet_archive_fetch",
        "description": "Search Internet Archive metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "keywords": {
                    "type": "string",
                    "description": "Nonblank Internet Archive search expression."
                },
                "fields": {
                    "anyOf": [
                        {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Nonempty list of metadata fields; defaults to None to use"
                },
                "rows": {
                    "type": "integer",
                    "description": "Records per page from 1 through 100. Defaults to 10."
                },
                "page": {
                    "type": "integer",
                    "description": "One-based page number of at least 1. Defaults to 1."
                },
                "sort": {
                    "type": "string",
                    "description": "Provider sort expression. Defaults to 'downloads desc'."
                },
                "media_type": {
                    "type": "string",
                    "description": "Optional media-type filter. Defaults to an empty string."
                },
                "collection": {
                    "type": "string",
                    "description": "Optional collection filter. Defaults to an empty string."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "keywords"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'internet_archive_fetch': internet_archive_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'internet_archive_fetch' ]
