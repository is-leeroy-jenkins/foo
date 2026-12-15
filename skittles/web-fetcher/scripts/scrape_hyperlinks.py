"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                scrape_hyperlinks.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='scrape_hyperlinks.py' company='Terry D. Eppler'>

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
    scrape_hyperlinks.py — WebFetcher skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from bs4 import BeautifulSoup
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

def scrape_hyperlinks( uri: str ) -> List[ str ] | None:
	"""Extract hyperlinks from a web page.

	Purpose:
	    Fetch the page and return distinct absolute HTTP or HTTPS anchor URLs in discovery order.

	Args:
	    uri (str): Nonblank target page URL.

	Returns:
	    List[str]: Extracted absolute HTTP or HTTPS anchor URLs, or an empty list when none are found.

	Raises:
	    Exception: Raised when validation, retrieval, or extraction fails.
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

	def fetch( url: str, time: int=10 ) -> Result | None:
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

	def extract_structured_data( url: str, html: str, selected_methods: Optional[ List[ str ] ]=None ) -> Dict[ str, List[ str ] ]:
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
		    Exception: Raised when validation, parsing, or extraction fails.
		"""
		try:
			throw_if( 'url', url )
			throw_if( 'html', html )
			state.source_url = url.strip( )
			state.source_html = html
			state.selected_methods = selected_methods or [ ]
			state.results = { }
			state.soup = BeautifulSoup( state.source_html, 'html.parser' )
			state.registry = { 'scrape_headings': ('Headings',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in
							state.soup.find_all( [ 'h1', 'h2', 'h3', 'h4', 'h5', 'h6' ] ) if
							tag.get_text( ' ', strip=True ) ]), 'scrape_paragraphs': ('Paragraphs',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in state.soup.find_all( 'p' )
							if tag.get_text( ' ', strip=True ) ]), 'scrape_lists': ('Lists',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in state.soup.find_all( 'li' )
							if tag.get_text( ' ', strip=True ) ]), 'scrape_tables': ('Tables',
					lambda: [ cell.get_text( ' ', strip=True ) for table in
							state.soup.find_all( 'table' ) for row in table.find_all( 'tr' ) for
							cell
							in row.find_all( [ 'td', 'th' ] ) if
							cell.get_text( ' ', strip=True ) ]), 'scrape_articles': ('Articles',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in
							state.soup.find_all( 'article' ) if tag.get_text( ' ', strip=True ) ]),
					'scrape_sections': ('Sections',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									state.soup.find_all( 'section' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_divisions': ('Divisions',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									state.soup.find_all( 'div' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_blockquotes': ('Blockquotes',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									state.soup.find_all( 'blockquote' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_hyperlinks': ('Hyperlinks',
							lambda: [ normalize_url( state.source_url, tag.get( 'href', '' ) )
									for tag in state.soup.find_all( 'a', href=True ) if
									normalize_url( state.source_url, tag.get( 'href',
										'' ) ) ]),
					'scrape_images': ('Images',
							lambda: [ normalize_url( state.source_url, tag.get( 'src', '' ) )
									for tag in state.soup.find_all( 'img', src=True ) if
									normalize_url( state.source_url, tag.get( 'src', '' ) ) ]),}

			for state.method_name in state.selected_methods:
				if state.method_name not in state.registry:
					continue

				state.label, state.extractor = state.registry[ state.method_name ]
				state.values = coerce_items( state.extractor( ) )
				state.deduped = [ ]
				state.seen = set( )
				for state.value in state.values:
					if state.value not in state.seen:
						state.seen.add( state.value )
						state.deduped.append( state.value )

				state.results[ state.label ] = state.deduped

			return state.results

		except Exception as exc:
			raise

	def normalize_url( base_url: str, href: str ) -> str:
		"""Resolve a hyperlink to an HTTP URL.

		Purpose:
		    Resolve relative references against the base URL, remove fragments, and supply a root path when absent. Reject unsupported schemes and hostless URLs.

		Args:
		    base_url (str): Base URL for resolving the reference.
		    href (str): Hyperlink reference to resolve.

		Returns:
		    str: Absolute HTTP or HTTPS URL, or an empty string for rejected references or errors.
		"""
		try:
			throw_if( 'base_url', base_url )
			throw_if( 'href', href )
			state.source_url = base_url.strip( )
			state.href = href.strip( )
			if state.href.startswith( ('mailto:', 'tel:', 'javascript:', '#') ):
				return ''

			state.absolute_url = urllib.parse.urljoin( state.source_url, state.href )
			state.parsed_url = urllib.parse.urlparse( state.absolute_url )
			if state.parsed_url.scheme not in ('http', 'https'):
				return ''

			if not state.parsed_url.netloc:
				return ''

			state.normalized_path = state.parsed_url.path or '/'
			state.normalized_url = state.parsed_url._replace( path=state.normalized_path,
				fragment='' )

			return state.normalized_url.geturl( )

		except Exception:
			return ''

	def coerce_items( value: Any ) -> List[ str ]:
		"""Convert extraction values into strings.

		Purpose:
		    Convert a scalar into a single string, convert non-None list entries to strings, or return an empty list for None.

		Args:
		    value (Any): Scalar, list, or None to convert.

		Returns:
		    List[str]: Converted strings in input order.
		"""
		if value is None:
			return [ ]

		if isinstance( value, list ):
			return [ str( item ) for item in value if item is not None ]

		return [ str( value ) ]

	try:
		throw_if( 'uri', uri )
		state.url = uri.strip( )
		fetch( state.url, time=state.timeout or 10 )
		return extract_structured_data( state.url,
			state.html or '', [ 'scrape_hyperlinks' ] ).get( 'Hyperlinks', [ ] )

	except Exception as exc:
		raise
