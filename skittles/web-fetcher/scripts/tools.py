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
from .fetchers import WebFetcher


def web_fetcher_fetch( url: str, time: int=10 ) -> Result | None:
	"""Retrieve a web page over HTTP.
	
	Purpose:
	   Send a GET request with configured headers and timeout, check its status, store HTML and a BeautifulSoup tree, and wrap the response in Result.
	
	Args:
	   url (str): Nonblank target URL.
	   time (int): Request timeout in seconds. Defaults to 10.
	
	Returns:
	   Result: Wrapper around the successful HTTP response.
	
	Raises:
	   Error: Raised when input validation, HTTP retrieval, parsing, or result construction fails.
	"""
	provider = WebFetcher( )
	return provider.fetch( url=url, time=time )


def web_fetcher_html_to_text( html: str ) -> str:
	"""Convert HTML into plain text.
	
	Purpose:
	   Remove script and style blocks, strip markup, and collapse whitespace, storing the resulting text.
	
	Args:
	   html (str): Nonblank HTML content.
	
	Returns:
	   str: Extracted text with whitespace collapsed.
	
	Raises:
	   Error: Raised when validation or text conversion fails.
	"""
	provider = WebFetcher( )
	return provider.html_to_text( html=html )


def web_fetcher_extract_title( html: str ) -> str:
	"""Extract the HTML page title.
	
	Purpose:
	   Read the title through BeautifulSoup, falling back to a regular-expression search, and collapse whitespace.
	
	Args:
	   html (str): Nonblank HTML content.
	
	Returns:
	   str: Normalized title, or an empty string when absent.
	
	Raises:
	   Error: Raised when validation or title extraction fails.
	"""
	provider = WebFetcher( )
	return provider.extract_title( html=html )


def web_fetcher_extract_links( base_url: str, html: str ) -> List[ str ]:
	"""Extract unique page hyperlinks.
	
	Purpose:
	   Parse anchor elements, resolve their references, and retain valid distinct URLs in discovery order.
	
	Args:
	   base_url (str): Base URL for resolving links.
	   html (str): Nonblank HTML content.
	
	Returns:
	   List[str]: Unique absolute HTTP or HTTPS hyperlinks.
	
	Raises:
	   Error: Raised when validation or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.extract_links( base_url=base_url, html=html )


def web_fetcher_extract_structured_data( url: str, html: str, selected_methods: Optional[ List[ str ] ]=None ) -> Dict[ str, List[ str ] ]:
	"""Extract selected HTML element groups.
	
	Purpose:
	   Run registered extractors for requested method names, ignore unknown names, and deduplicate each group while retaining discovery order.
	
	Args:
	   url (str): Page URL used to resolve links and images.
	   html (str): Nonblank HTML content.
	   selected_methods (Optional[List[str]]): Extractor method names. Defaults to None, which selects no groups.
	
	Returns:
	   Dict[str, List[str]]: Display labels mapped to distinct text or URL values.
	
	Raises:
	   Error: Raised when validation, parsing, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.extract_structured_data( url=url, html=html, selected_methods=selected_methods )


def web_fetcher_scrape_paragraphs( uri: str ) -> List[ str ] | None:
	"""Extract paragraphs from a web page.
	
	Purpose:
	   Fetch the page and return distinct paragraph text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted paragraph text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_paragraphs( uri=uri )


def web_fetcher_scrape_lists( uri: str ) -> List[ str ] | None:
	"""Extract lists from a web page.
	
	Purpose:
	   Fetch the page and return distinct individual list-item text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted individual list-item text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_lists( uri=uri )


def web_fetcher_scrape_tables( uri: str ) -> List[ str ] | None:
	"""Extract tables from a web page.
	
	Purpose:
	   Fetch the page and return distinct individual table header and data cell text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted individual table header and data cell text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_tables( uri=uri )


def web_fetcher_scrape_articles( uri: str ) -> List[ str ] | None:
	"""Extract articles from a web page.
	
	Purpose:
	   Fetch the page and return distinct article element text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted article element text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_articles( uri=uri )


def web_fetcher_scrape_headings( uri: str ) -> List[ str ] | None:
	"""Extract headings from a web page.
	
	Purpose:
	   Fetch the page and return distinct heading text from h1 through h6 elements in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted heading text from h1 through h6 elements, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_headings( uri=uri )


def web_fetcher_scrape_divisions( uri: str ) -> List[ str ] | None:
	"""Extract divisions from a web page.
	
	Purpose:
	   Fetch the page and return distinct div element text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted div element text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_divisions( uri=uri )


def web_fetcher_scrape_sections( uri: str ) -> List[ str ] | None:
	"""Extract sections from a web page.
	
	Purpose:
	   Fetch the page and return distinct section element text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted section element text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_sections( uri=uri )


def web_fetcher_scrape_blockquotes( uri: str ) -> List[ str ] | None:
	"""Extract blockquotes from a web page.
	
	Purpose:
	   Fetch the page and return distinct blockquote text in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted blockquote text, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_blockquotes( uri=uri )


def web_fetcher_scrape_hyperlinks( uri: str ) -> List[ str ] | None:
	"""Extract hyperlinks from a web page.
	
	Purpose:
	   Fetch the page and return distinct absolute HTTP or HTTPS anchor URLs in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted absolute HTTP or HTTPS anchor URLs, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_hyperlinks( uri=uri )


def web_fetcher_scrape_images( uri: str ) -> List[ str ] | None:
	"""Extract images from a web page.
	
	Purpose:
	   Fetch the page and return distinct absolute HTTP or HTTPS image source URLs in discovery order.
	
	Args:
	   uri (str): Nonblank target page URL.
	
	Returns:
	   List[str]: Extracted absolute HTTP or HTTPS image source URLs, or an empty list when none are found.
	
	Raises:
	   Error: Raised when validation, retrieval, or extraction fails.
	"""
	provider = WebFetcher( )
	return provider.scrape_images( uri=uri )

TOOL_SCHEMAS = [
    {
        "name": "web_fetcher_fetch",
        "description": "Retrieve a web page over HTTP.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Nonblank target URL."
                },
                "time": {
                    "type": "integer",
                    "description": "Request timeout in seconds. Defaults to 10."
                }
            },
            "required": [
                "url"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_html_to_text",
        "description": "Convert HTML into plain text.",
        "parameters": {
            "type": "object",
            "properties": {
                "html": {
                    "type": "string",
                    "description": "Nonblank HTML content."
                }
            },
            "required": [
                "html"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_extract_title",
        "description": "Extract the HTML page title.",
        "parameters": {
            "type": "object",
            "properties": {
                "html": {
                    "type": "string",
                    "description": "Nonblank HTML content."
                }
            },
            "required": [
                "html"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_extract_links",
        "description": "Extract unique page hyperlinks.",
        "parameters": {
            "type": "object",
            "properties": {
                "base_url": {
                    "type": "string",
                    "description": "Base URL for resolving links."
                },
                "html": {
                    "type": "string",
                    "description": "Nonblank HTML content."
                }
            },
            "required": [
                "base_url",
                "html"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_extract_structured_data",
        "description": "Extract selected HTML element groups.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Page URL used to resolve links and images."
                },
                "html": {
                    "type": "string",
                    "description": "Nonblank HTML content."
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
                    "description": "Extractor method names. Defaults to None, which selects no groups."
                }
            },
            "required": [
                "url",
                "html"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_paragraphs",
        "description": "Extract paragraphs from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_lists",
        "description": "Extract lists from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_tables",
        "description": "Extract tables from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_articles",
        "description": "Extract articles from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_headings",
        "description": "Extract headings from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_divisions",
        "description": "Extract divisions from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_sections",
        "description": "Extract sections from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_blockquotes",
        "description": "Extract blockquotes from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_hyperlinks",
        "description": "Extract hyperlinks from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "web_fetcher_scrape_images",
        "description": "Extract images from a web page.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {
                    "type": "string",
                    "description": "Nonblank target page URL."
                }
            },
            "required": [
                "uri"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'web_fetcher_fetch': web_fetcher_fetch,
	'web_fetcher_html_to_text': web_fetcher_html_to_text,
	'web_fetcher_extract_title': web_fetcher_extract_title,
	'web_fetcher_extract_links': web_fetcher_extract_links,
	'web_fetcher_extract_structured_data': web_fetcher_extract_structured_data,
	'web_fetcher_scrape_paragraphs': web_fetcher_scrape_paragraphs,
	'web_fetcher_scrape_lists': web_fetcher_scrape_lists,
	'web_fetcher_scrape_tables': web_fetcher_scrape_tables,
	'web_fetcher_scrape_articles': web_fetcher_scrape_articles,
	'web_fetcher_scrape_headings': web_fetcher_scrape_headings,
	'web_fetcher_scrape_divisions': web_fetcher_scrape_divisions,
	'web_fetcher_scrape_sections': web_fetcher_scrape_sections,
	'web_fetcher_scrape_blockquotes': web_fetcher_scrape_blockquotes,
	'web_fetcher_scrape_hyperlinks': web_fetcher_scrape_hyperlinks,
	'web_fetcher_scrape_images': web_fetcher_scrape_images,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'web_fetcher_fetch', 'web_fetcher_html_to_text', 'web_fetcher_extract_title', 'web_fetcher_extract_links', 'web_fetcher_extract_structured_data', 'web_fetcher_scrape_paragraphs', 'web_fetcher_scrape_lists', 'web_fetcher_scrape_tables', 'web_fetcher_scrape_articles', 'web_fetcher_scrape_headings', 'web_fetcher_scrape_divisions', 'web_fetcher_scrape_sections', 'web_fetcher_scrape_blockquotes', 'web_fetcher_scrape_hyperlinks', 'web_fetcher_scrape_images' ]
