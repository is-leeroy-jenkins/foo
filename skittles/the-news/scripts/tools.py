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
from .fetchers import TheNews


def the_news_fetch( endpoint: str='all', query: str='', language: str='en', categories: str='', exclude_categories: str='', locale: str='', domains: str='', exclude_domains: str='', source_ids: str='', exclude_source_ids: str='', published_after: str='', published_before: str='', published_on: str='', sort: str='published_at', limit: int=10, page: int=1, include_similar: bool=True, headlines_per_category: int=6, time: int=10 ) -> Dict[ str, Any ]:
	"""Retrieve news articles, headlines, or sources.
	
	Purpose:
	   Select the requested endpoint, assemble only its applicable filters with the configured
	   API token, send an HTTP GET request, check its status, and return decoded JSON.
	
	Args:
	   endpoint (str): Supported endpoint: all, top, headlines, or sources. Defaults to 'all'.
	   query (str): Article search expression for all and top. Defaults to an empty string.
	   language (str): Language filter. Defaults to 'en'.
	   categories (str): Included categories for all, top, and sources. Defaults to an empty
	       string.
	   exclude_categories (str): Excluded categories for all, top, and sources. Defaults to an
	       empty string.
	   locale (str): Locale filter for top and headlines. Defaults to an empty string.
	   domains (str): Included publisher domains for article and headline retrieval. Defaults to
	       an empty string.
	   exclude_domains (str): Excluded publisher domains for article and headline retrieval.
	       Defaults to an empty string.
	   source_ids (str): Included source identifiers for article and headline retrieval. Defaults
	       to an empty string.
	   exclude_source_ids (str): Excluded source identifiers for article and headline retrieval.
	       Defaults to an empty string.
	   published_after (str): Lower publication-date filter for all and top. Defaults to an empty
	       string.
	   published_before (str): Upper publication-date filter for all and top. Defaults to an
	       empty string.
	   published_on (str): Exact publication-date filter for article and headline retrieval.
	       Defaults to an empty string.
	   sort (str): Article sort expression for all and top. Defaults to 'published_at'.
	   limit (int): Requested article count for all and top. Defaults to 10.
	   page (int): Requested result page for all, top, and sources. Defaults to 1.
	   include_similar (bool): Include similar articles in headlines mode. Defaults to True.
	   headlines_per_category (int): Requested headlines per category in headlines mode. Defaults
	       to 6.
	   time (int): HTTP request timeout in seconds. Defaults to 10.
	
	Returns:
	   Dict[str, Any]: Decoded provider JSON, whose structure depends on the endpoint.
	
	Raises:
	   Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
	"""
	provider = TheNews( )
	return provider.fetch( endpoint=endpoint, query=query, language=language, categories=categories, exclude_categories=exclude_categories, locale=locale, domains=domains, exclude_domains=exclude_domains, source_ids=source_ids, exclude_source_ids=exclude_source_ids, published_after=published_after, published_before=published_before, published_on=published_on, sort=sort, limit=limit, page=page, include_similar=include_similar, headlines_per_category=headlines_per_category, time=time )

TOOL_SCHEMAS = [
    {
        "name": "the_news_fetch",
        "description": "Retrieve news articles, headlines, or sources.",
        "parameters": {
            "type": "object",
            "properties": {
                "endpoint": {
                    "type": "string",
                    "description": "Supported endpoint: all, top, headlines, or sources. Defaults to 'all'."
                },
                "query": {
                    "type": "string",
                    "description": "Article search expression for all and top. Defaults to an empty string."
                },
                "language": {
                    "type": "string",
                    "description": "Language filter. Defaults to 'en'."
                },
                "categories": {
                    "type": "string",
                    "description": "Included categories for all, top, and sources. Defaults to an empty"
                },
                "exclude_categories": {
                    "type": "string",
                    "description": "Excluded categories for all, top, and sources. Defaults to an"
                },
                "locale": {
                    "type": "string",
                    "description": "Locale filter for top and headlines. Defaults to an empty string."
                },
                "domains": {
                    "type": "string",
                    "description": "Included publisher domains for article and headline retrieval. Defaults to"
                },
                "exclude_domains": {
                    "type": "string",
                    "description": "Excluded publisher domains for article and headline retrieval."
                },
                "source_ids": {
                    "type": "string",
                    "description": "Included source identifiers for article and headline retrieval. Defaults"
                },
                "exclude_source_ids": {
                    "type": "string",
                    "description": "Excluded source identifiers for article and headline retrieval."
                },
                "published_after": {
                    "type": "string",
                    "description": "Lower publication-date filter for all and top. Defaults to an empty"
                },
                "published_before": {
                    "type": "string",
                    "description": "Upper publication-date filter for all and top. Defaults to an"
                },
                "published_on": {
                    "type": "string",
                    "description": "Exact publication-date filter for article and headline retrieval."
                },
                "sort": {
                    "type": "string",
                    "description": "Article sort expression for all and top. Defaults to 'published_at'."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested article count for all and top. Defaults to 10."
                },
                "page": {
                    "type": "integer",
                    "description": "Requested result page for all, top, and sources. Defaults to 1."
                },
                "include_similar": {
                    "type": "boolean",
                    "description": "Include similar articles in headlines mode. Defaults to True."
                },
                "headlines_per_category": {
                    "type": "integer",
                    "description": "Requested headlines per category in headlines mode. Defaults"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 10."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'the_news_fetch': the_news_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'the_news_fetch' ]
