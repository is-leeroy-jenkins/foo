"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch.py' company='Terry D. Eppler'>

	     Foo is a python framework for web scraping information into ML pipelines.
	     Copyright ©  2025  Terry Eppler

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
    fetch.py — WebCrawler skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from requests import Response

def throw_if( name: str, value: object ) -> None:
	"""Throw if.

	Purpose:
	    Validates that a required argument contains a usable value so failures occur before
	    provider, filesystem, or parsing work begins.

	Args:
	    name (str): Argument name included in validation error messages.
	    value (object): Candidate value to validate or normalize.

	Returns:
	    None: This method updates instance state or validates input and does not return a value.

	Raises:
	    ValueError: Raised when the method cannot satisfy its documented value requirement.
	"""
	if value is None:
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	
	if isinstance( value, str ) and not value.strip( ):
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	
	if isinstance( value, (list, tuple, dict, set) ) and len( value ) == 0:
		raise ValueError( f'Argument "{name}" cannot be empty!' )

class Result( ):
	"""Represent an HTTP response result.

	Purpose:
		Stores the normalized outcome of a single HTTP response in a small object that is
		easy to inspect, serialize, and pass between Foo components. The container keeps
		the original response object together with common response fields such as URL,
		status code, text, encoding, and headers.

	Attributes:
		url (Optional[str]): Final response URL.
		status_code (Optional[int]): HTTP status code returned by the server.
		text (Optional[str]): Response body text.
		encoding (Optional[str]): Response text encoding reported by ``requests``.
		headers (Optional[str]): Response headers captured from the source response.
		response (Optional[Response]): Original ``requests.Response`` object.
	"""
	url: Optional[ str ]
	status_code: Optional[ int ]
	text: Optional[ str ]
	encoding: Optional[ str ]
	headers: Optional[ str ]
	response: Optional[ Response ]
	
	def __init__( self, response: Response ) -> None:
		"""Initialize the result from a response object.

		Purpose:
			Copies the primary fields from a ``requests.Response`` object into stable
			instance members. This constructor performs only local assignment and keeps
			the original response available for callers that need access to the complete
			upstream response object.

		Args:
			response (Response): Source response object returned by ``requests``.
		"""
		self.response = response
		self.url = response.url
		self.status_code = response.status_code
		self.text = response.text
		self.encoding = response.encoding
		self.headers = response.headers
	
	def __dir__( self ) -> list[ str ]:
		"""Return visible member names.

		Purpose:
			Provides a stable ordering of attributes and methods for interactive use,
			debugging, documentation surfaces, and UI inspector tooling that displays
			available result members.

		Returns:
			Ordered member names exposed by the result container.
		"""
		return [ 'url',
		         'status_code',
		         'text',
		         'encoding',
		         'headers',
		         'has_html',
		         'to_dict',
		         'from_response' ]
	
	def to_dict( self ) -> Dict[ str, Any ]:
		"""Convert the result to a dictionary.

		Purpose:
			Produces a plain dictionary representation of the result for serialization,
			testing, UI display, or downstream processing. Response headers are copied
			into a standard dictionary so callers receive a detached, JSON-friendly
			mapping rather than the mutable header object from ``requests``.

		Returns:
			Dictionary containing the result URL, status code, text, encoding, and headers.
		"""
		return \
			{
					'url': self.url,
					'status_code': self.status_code,
					'text': self.text,
					'encoding': self.encoding,
					'headers': dict( self.headers ),
			}
	
	@property
	def has_html( self ) -> bool:
		"""Indicate whether response text is available.

		Purpose:
			Reports whether the result contains text content in the response body. The
			property is used as a lightweight availability check by fetcher, scraper,
			and writer workflows before rendering or serializing response content.

		Returns:
			True when response text is represented as a string; otherwise, False.
		"""
		return isinstance( self.text, str )

def fetch( url: str, time: int=10 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> Result | None:
	"""Retrieve a page using HTTP or Chromium.

	Purpose:
	    Use Playwright when enabled, storing rendered HTML and a parsed document; otherwise delegate to WebFetcher.fetch.

	Args:
	    url (str): Nonblank page URL.
	    time (int): Timeout in seconds. Defaults to 10.

	Returns:
	    Result | None: HTTP response wrapper in HTTP mode; None in browser mode.

	Raises:
	    Exception: Raised when validation, retrieval, or rendering fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.timeout = 10
	state.re_tag = re.compile( r'<[^>]+>' )
	state.re_ws = re.compile( r'\s+' )
	state.url = None
	state.html = None
	state.text = None
	state.source_url = None
	state.source_html = None
	state.selected_methods = None
	state.response = None
	state.result = None
	state.soup = None
	state.headers = { }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	state.headers[ 'User-Agent' ] = state.agents
	state.headers[ 'Accept' ] = ('text/html,application/xhtml+xml,application/xml;q=0.9,'
	                            '*/*;q=0.8')
	state.browser_context = None
	state.raw_url = None
	state.raw_html = None
	state.response = None
	state.pages = [ ]
	state.summary = { }
	state.use_playwright = use_playwright
	if headers is not None:
		state.headers = headers

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	def render_with_playwright( url: str, timeout: int=15 ) -> str:
		"""Render a web page using Chromium.

		Purpose:
		    Launch Chromium, navigate to the requested URL, wait for network idle, obtain the rendered HTML, and close the browser on success.

		Args:
		    url (str): Nonblank page URL.
		    timeout (int): Navigation and network-idle timeout in seconds for each operation. Defaults to 15.

		Returns:
		    str: Rendered page HTML.

		Raises:
		    Exception: Raised when validation or browser rendering fails.
		"""
		try:


			throw_if( 'url', url )

			throw_if( 'timeout', timeout )

			state.url = url
			state.timeout = timeout
			with sync_playwright( ) as p:
				browser = p.chromium.launch( )
				page = browser.new_page( )
				page.goto( state.url, timeout=state.timeout * 1000 )
				page.wait_for_load_state( 'networkidle', timeout=state.timeout * 1000 )
				html = page.content( )
				browser.close( )
				return html

		except Exception as exc:
			raise

	def fetch_http( url: str, time: int=10 ) -> Result | None:
		"""Retrieve a web page over HTTP.

		Purpose:
		    Send a GET request with configured headers and timeout, check its status, store HTML and a BeautifulSoup tree, and wrap the response in Result.

		Args:
		    url (str): Nonblank target URL.
		    time (int): Request timeout in seconds. Defaults to 10.

		Returns:
		    Result: Wrapper around the successful HTTP response.

		Raises:
		    Exception: Raised when input validation, HTTP retrieval, parsing, or result construction fails.
		"""
		try:

			throw_if( 'url', url )

			state.url = url

			throw_if( 'time', time )
			state.timeout = time
			state.response = requests.get( url=state.url, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.html = state.response.text or ''
			state.soup = BeautifulSoup( state.html, 'html.parser' )
			state.result = Result( state.response )

			return state.result

		except Exception as exc:
			raise

	try:
		throw_if( 'url', url )
		if state.use_playwright:
			state.url = url.strip( )

			throw_if( 'time', time )
			state.timeout = time
			state.raw_url = state.url
			state.raw_html = render_with_playwright( state.url, timeout=state.timeout )
			state.html = state.raw_html or ''
			state.soup = BeautifulSoup( state.html, 'html.parser' )
			return None

		return fetch_http( url=url, time=time )

	except Exception as exc:
		raise
