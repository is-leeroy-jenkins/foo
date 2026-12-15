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
from .core import Result
from .fetchers import WebCrawler


def web_crawler_fetch( url: str, time: int=10 ) -> Result | None:
	"""Retrieve a page using HTTP or Chromium.
	
	Purpose:
	   Use Playwright when enabled, storing rendered HTML and a parsed document; otherwise delegate to WebFetcher.fetch.
	
	Args:
	   url (str): Nonblank page URL.
	   time (int): Timeout in seconds. Defaults to 10.
	
	Returns:
	   Result | None: HTTP response wrapper in HTTP mode; None in browser mode.
	
	Raises:
	   Error: Raised when validation, retrieval, or rendering fails.
	"""
	provider = WebCrawler( )
	return provider.fetch( url=url, time=time )


def web_crawler_render_with_playwright( url: str, timeout: int=15 ) -> str:
	"""Render a web page using Chromium.
	
	Purpose:
	   Launch Chromium, navigate to the requested URL, wait for network idle, obtain the rendered HTML, and close the browser on success.
	
	Args:
	   url (str): Nonblank page URL.
	   timeout (int): Navigation and network-idle timeout in seconds for each operation. Defaults to 15.
	
	Returns:
	   str: Rendered page HTML.
	
	Raises:
	   Error: Raised when validation or browser rendering fails.
	"""
	provider = WebCrawler( )
	return provider.render_with_playwright( url=url, timeout=timeout )


def web_crawler_scrape_page( url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, request_timeout: int=10, max_bytes: int=1000000 ) -> Dict[ str, Any ]:
	"""Retrieve and extract a single page.
	
	Purpose:
	   Collect response metadata, links, selected text and HTML groups, and content size. Truncate HTML by UTF-8 byte count before extraction when the positive limit is exceeded; record failures in the result.
	
	Args:
	   url (str): Page URL.
	   include_title (bool): Include page title. Defaults to True.
	   include_basic_text (bool): Include extracted plain text. Defaults to True.
	   include_raw_html (bool): Include raw or truncated HTML. Defaults to False.
	   selected_methods (Optional[List[str]]): Registered extraction method names. Defaults to None, selecting no groups.
	   request_timeout (int): Retrieval timeout in seconds. Defaults to 10.
	   max_bytes (int): Maximum retained HTML bytes before extraction; nonpositive values disable truncation. Defaults to 1000000.
	
	Returns:
	   Dict[str, Any]: Page URL, status, encoding, title, plain text, HTML, links, structured data, errors, original byte count, and truncation flag.
	"""
	provider = WebCrawler( )
	return provider.scrape_page( url=url, include_title=include_title, include_basic_text=include_basic_text, include_raw_html=include_raw_html, selected_methods=selected_methods, request_timeout=request_timeout, max_bytes=max_bytes )


def web_crawler_crawl( seed_url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, recursive: bool=False, max_depth: int=1, max_pages: int=10, same_domain_only: bool=True, request_timeout: int=10, delay_seconds: float=0.25, max_bytes: int=1000000 ) -> Dict[ str, Any ]:
	"""Traverse and extract linked pages.
	
	Purpose:
	   Process the normalized seed and optionally discovered links in breadth-first order, respecting depth, page, and host limits. Store collected pages and a traversal summary.
	
	Args:
	   seed_url (str): Nonblank absolute HTTP or HTTPS starting URL.
	   include_title (bool): Include page titles. Defaults to True.
	   include_basic_text (bool): Include plain text. Defaults to True.
	   include_raw_html (bool): Include HTML. Defaults to False.
	   selected_methods (Optional[List[str]]): Registered extraction method names. Defaults to None, selecting no groups.
	   recursive (bool): Follow discovered links. Defaults to False.
	   max_depth (int): Maximum link depth from the seed at depth zero. Defaults to 1.
	   max_pages (int): Maximum number of processed pages. Defaults to 10.
	   same_domain_only (bool): Restrict discovered links to the seed network location. Defaults to True.
	   request_timeout (int): Per-page retrieval timeout in seconds. Defaults to 10.
	   delay_seconds (float): Delay in seconds when queued pages remain; nonpositive values disable waiting. Defaults to 0.25.
	   max_bytes (int): Per-page retained HTML byte limit; nonpositive values disable truncation. Defaults to 1000000.
	
	Returns:
	   Dict[str, Any]: Pages with traversal depths and summary metrics, configuration, timing, and visited and skipped URLs.
	
	Raises:
	   Error: Raised when crawl setup or traversal fails; individual page failures are recorded in page results.
	"""
	provider = WebCrawler( )
	return provider.crawl( seed_url=seed_url, include_title=include_title, include_basic_text=include_basic_text, include_raw_html=include_raw_html, selected_methods=selected_methods, recursive=recursive, max_depth=max_depth, max_pages=max_pages, same_domain_only=same_domain_only, request_timeout=request_timeout, delay_seconds=delay_seconds, max_bytes=max_bytes )

TOOL_SCHEMAS = [
    {
        "name": "web_crawler_fetch",
        "description": "Retrieve a page using HTTP or Chromium.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Nonblank page URL."
                },
                "time": {
                    "type": "integer",
                    "description": "Timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "url"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_crawler_render_with_playwright",
        "description": "Render a web page using Chromium.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Nonblank page URL."
                },
                "timeout": {
                    "type": "integer",
                    "description": "Navigation and network-idle timeout in seconds for each operation. Defaults to 15."
                }
            },
            "required": [
                "url"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_crawler_scrape_page",
        "description": "Retrieve and extract a single page.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Page URL."
                },
                "include_title": {
                    "type": "boolean",
                    "description": "Include page title. Defaults to True."
                },
                "include_basic_text": {
                    "type": "boolean",
                    "description": "Include extracted plain text. Defaults to True."
                },
                "include_raw_html": {
                    "type": "boolean",
                    "description": "Include raw or truncated HTML. Defaults to False."
                },
                "selected_methods": {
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
                    "description": "Registered extraction method names. Defaults to None, selecting no groups."
                },
                "request_timeout": {
                    "type": "integer",
                    "description": "Retrieval timeout in seconds. Defaults to 10."
                },
                "max_bytes": {
                    "type": "integer",
                    "description": "Maximum retained HTML bytes before extraction; nonpositive values disable truncation. Defaults to 1000000."
                }
            },
            "required": [
                "url"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_crawler_crawl",
        "description": "Traverse and extract linked pages.",
        "parameters": {
            "type": "object",
            "properties": {
                "seed_url": {
                    "type": "string",
                    "description": "Nonblank absolute HTTP or HTTPS starting URL."
                },
                "include_title": {
                    "type": "boolean",
                    "description": "Include page titles. Defaults to True."
                },
                "include_basic_text": {
                    "type": "boolean",
                    "description": "Include plain text. Defaults to True."
                },
                "include_raw_html": {
                    "type": "boolean",
                    "description": "Include HTML. Defaults to False."
                },
                "selected_methods": {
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
                    "description": "Registered extraction method names. Defaults to None, selecting no groups."
                },
                "recursive": {
                    "type": "boolean",
                    "description": "Follow discovered links. Defaults to False."
                },
                "max_depth": {
                    "type": "integer",
                    "description": "Maximum link depth from the seed at depth zero. Defaults to 1."
                },
                "max_pages": {
                    "type": "integer",
                    "description": "Maximum number of processed pages. Defaults to 10."
                },
                "same_domain_only": {
                    "type": "boolean",
                    "description": "Restrict discovered links to the seed network location. Defaults to True."
                },
                "request_timeout": {
                    "type": "integer",
                    "description": "Per-page retrieval timeout in seconds. Defaults to 10."
                },
                "delay_seconds": {
                    "type": "number",
                    "description": "Delay in seconds when queued pages remain; nonpositive values disable waiting. Defaults to 0.25."
                },
                "max_bytes": {
                    "type": "integer",
                    "description": "Per-page retained HTML byte limit; nonpositive values disable truncation. Defaults to 1000000."
                }
            },
            "required": [
                "seed_url"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'web_crawler_fetch': web_crawler_fetch,
	'web_crawler_render_with_playwright': web_crawler_render_with_playwright,
	'web_crawler_scrape_page': web_crawler_scrape_page,
	'web_crawler_crawl': web_crawler_crawl,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'web_crawler_fetch', 'web_crawler_render_with_playwright', 'web_crawler_scrape_page', 'web_crawler_crawl' ]
