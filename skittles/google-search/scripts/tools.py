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
from .fetchers import GoogleSearch


def google_search_fetch( keywords: str, results: int=10, start: int=1, exact_terms: str='', exclude_terms: str='', file_type: str='', date_restrict: str='', gl: str='', lr: str='', safe: str='off', search_type: str='', site_search: str='', site_search_filter: str='', sort: str='', img_size: str='', img_type: str='', img_color_type: str='', img_dominant_color: str='', time: int=10, cse_id: str=None ) -> Dict[ str, Any ] | None:
	"""Execute a Google Custom Search request.
	
	Purpose:
	   Validate the nonblank query and requested result bounds, retain any supplied search engine
	   override, assemble search filters, send an HTTP GET request, and store the decoded JSON
	   response. Image filters are included only for image searches.
	
	Args:
	   keywords (str): Nonblank search query.
	   results (int): Requested number of results, from 1 through 10. Defaults to 10.
	   start (int): One-based start index, from 1 through 91. Defaults to 1.
	   exact_terms (str): Required exact phrase. Defaults to an empty string.
	   exclude_terms (str): Excluded search terms. Defaults to an empty string.
	   file_type (str): File extension restriction. Defaults to an empty string.
	   date_restrict (str): Relative date restriction expression. Defaults to an empty string.
	   gl (str): Country code for geographic relevance. Defaults to an empty string.
	   lr (str): Language restriction expression. Defaults to an empty string.
	   safe (str): SafeSearch setting. Defaults to 'off'.
	   search_type (str): Search type; 'image' enables image filters. Defaults to an empty string
	       for web search.
	   site_search (str): Site to include or exclude. Defaults to an empty string.
	   site_search_filter (str): Site inclusion or exclusion setting. Defaults to an empty
	       string.
	   sort (str): Provider sort expression. Defaults to an empty string.
	   img_size (str): Image size filter. Defaults to an empty string.
	   img_type (str): Image type filter. Defaults to an empty string.
	   img_color_type (str): Image color type filter. Defaults to an empty string.
	   img_dominant_color (str): Dominant image color filter. Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 10.
	   cse_id (str | None): Optional search engine override retained by the instance; defaults to
	       None to keep the current identifier.
	
	Returns:
	   Dict[str, Any]: Decoded Custom Search JSON response, without record normalization.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
	"""
	provider = GoogleSearch( )
	return provider.fetch( keywords=keywords, results=results, start=start, exact_terms=exact_terms, exclude_terms=exclude_terms, file_type=file_type, date_restrict=date_restrict, gl=gl, lr=lr, safe=safe, search_type=search_type, site_search=site_search, site_search_filter=site_search_filter, sort=sort, img_size=img_size, img_type=img_type, img_color_type=img_color_type, img_dominant_color=img_dominant_color, time=time, cse_id=cse_id )

TOOL_SCHEMAS = [
    {
        "name": "google_search_fetch",
        "description": "Execute a Google Custom Search request.",
        "parameters": {
            "type": "object",
            "properties": {
                "keywords": {
                    "type": "string",
                    "description": "Nonblank search query."
                },
                "results": {
                    "type": "integer",
                    "description": "Requested number of results, from 1 through 10. Defaults to 10."
                },
                "start": {
                    "type": "integer",
                    "description": "One-based start index, from 1 through 91. Defaults to 1."
                },
                "exact_terms": {
                    "type": "string",
                    "description": "Required exact phrase. Defaults to an empty string."
                },
                "exclude_terms": {
                    "type": "string",
                    "description": "Excluded search terms. Defaults to an empty string."
                },
                "file_type": {
                    "type": "string",
                    "description": "File extension restriction. Defaults to an empty string."
                },
                "date_restrict": {
                    "type": "string",
                    "description": "Relative date restriction expression. Defaults to an empty string."
                },
                "gl": {
                    "type": "string",
                    "description": "Country code for geographic relevance. Defaults to an empty string."
                },
                "lr": {
                    "type": "string",
                    "description": "Language restriction expression. Defaults to an empty string."
                },
                "safe": {
                    "type": "string",
                    "description": "SafeSearch setting. Defaults to 'off'."
                },
                "search_type": {
                    "type": "string",
                    "description": "Search type; 'image' enables image filters. Defaults to an empty string"
                },
                "site_search": {
                    "type": "string",
                    "description": "Site to include or exclude. Defaults to an empty string."
                },
                "site_search_filter": {
                    "type": "string",
                    "description": "Site inclusion or exclusion setting. Defaults to an empty"
                },
                "sort": {
                    "type": "string",
                    "description": "Provider sort expression. Defaults to an empty string."
                },
                "img_size": {
                    "type": "string",
                    "description": "Image size filter. Defaults to an empty string."
                },
                "img_type": {
                    "type": "string",
                    "description": "Image type filter. Defaults to an empty string."
                },
                "img_color_type": {
                    "type": "string",
                    "description": "Image color type filter. Defaults to an empty string."
                },
                "img_dominant_color": {
                    "type": "string",
                    "description": "Dominant image color filter. Defaults to an empty string."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 10."
                },
                "cse_id": {
                    "anyOf": [
                        {
                            "type": "string"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Optional search engine override retained by the instance; defaults to"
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
	'google_search_fetch': google_search_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'google_search_fetch' ]
