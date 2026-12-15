'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetchers.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="fetchers.py" company="Terry D. Eppler">

	     fetchers.py
	     Copyright ©  2022  Terry Eppler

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
    fetchers.py
  </summary>
  ******************************************************************************************
'''
from __future__ import annotations

import datetime as dt
import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

if __package__:
	from . import config as cfg
	from .boogr import Error, Logger
	from .core import Result
else:
	import config as cfg
	from boogr import Error, Logger
	from core import Result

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

class Fetcher:
	"""Shared retrieval contract and request state.

	Purpose:
	    Defines the common instance state for Foo retrieval adapters. Subclasses implement the fetch operation and determine the concrete result format.

	Attributes:
	    timeout (Optional[int]): Request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest resource URL.
	    result (Optional[Result]): Base retrieval result; concrete adapters may use other formats.
	    query (Optional[str]): Latest search or provider query.
	"""
	timeout: Optional[ int ]
	headers: Optional[ Dict[ str, Any ] ]
	response: Optional[ Response ]
	url: Optional[ str ]
	result: Optional[ Result ]
	query: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize shared retrieval state.

		Purpose:
		    Set timeout, headers, response, URL, result, and query to None without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		self.timeout = None
		self.headers = None
		self.response = None
		self.url = None
		self.result = None
		self.query = None
	
	def __dir__( self ) -> list[ str ]:
		"""Return exposed base member names.

		Purpose:
		    Provide the explicit member list used by dir() for the base retrieval adapter.

		Returns:
		    list[str]: Timeout, headers, response, URL, result, query, and fetch member names.
		"""
		return [ 'timeout', 'headers', 'response', 'url', 'result', 'query', 'fetch' ]
	
	def fetch( self, query: str, url: str, time: int=10 ) -> Result | None:
		"""Define the subclass retrieval contract.

		Purpose:
		    Provide the base method signature for retrieval adapters. This implementation always raises NotImplementedError and issues no request.

		Args:
		    query (str): Search text or provider query.
		    url (str): Target resource URL.
		    time (int): Requested timeout in seconds. Defaults to 10.

		Returns:
		    Result | None: Declared subclass result contract; the base method never returns.

		Raises:
		    NotImplementedError: Always raised because subclasses must implement retrieval.
		"""
		raise NotImplementedError( 'Must be implemented by a subclass.' )

class WebFetcher( Fetcher ):
	"""HTTP and HTML retrieval adapter.

	Purpose:
	    Fetches web pages over HTTP and exposes text conversion, URL resolution, link discovery, structured extraction, and function-schema construction.

	Attributes:
	    soup (Optional[BeautifulSoup]): Parsed HTML document tree.
	    agents (Optional[str]): Configured HTTP user-agent.
	    url (Optional[str]): Latest requested page URL.
	    html (Optional[str]): HTML returned by the latest request.
	    text (Optional[str]): Latest extracted or supplied text.
	    source_url (Optional[str]): Base URL used during extraction or link resolution.
	    source_html (Optional[str]): HTML supplied to an extraction method.
	    selected_methods (Optional[List[str]]): Selected structured extraction method names.
	    re_tag (Optional[Pattern]): Compiled markup-removal expression.
	    re_ws (Optional[Pattern]): Compiled whitespace expression.
	    response (Optional[Response]): Latest HTTP response.
	    result (Optional[Result]): Latest HTTP response wrapper.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    timeout (Optional[int]): Request timeout in seconds.
	    limit (int): Most recent text truncation character count.
	    href (str): Current hyperlink reference.
	    absolute_url (str): Resolved hyperlink before normalization.
	    parsed_url (urllib.parse.ParseResult): Parsed resolved hyperlink.
	    normalized_path (str): Resolved URL path or root path.
	    normalized_url (urllib.parse.ParseResult): Parsed URL with normalized path and no fragment.
	    left_url (str): First URL in the latest host comparison.
	    right_url (str): Second URL in the latest host comparison.
	    left_host (str): First parsed network location.
	    right_host (str): Second parsed network location.
	    results (List[str] | Dict[str, List[str]]): Latest link list or structured extraction groups.
	    seen (set[str]): Values encountered during deduplication.
	    candidate (str): Current normalized hyperlink candidate.
	    registry (Dict[str, Tuple[str, Any]]): Extraction method names mapped to display labels and callable extractors.
	    method_name (str): Current structured extraction method name.
	    label (str): Display label for the active extractor.
	    extractor (Any): Callable for the active extraction group.
	    values (List[str]): Current group values before deduplication.
	    deduped (List[str]): Current group values after deduplication.
	    value (str): Current value considered during deduplication.
	"""
	soup: Optional[ BeautifulSoup ]
	agents: Optional[ str ]
	url: Optional[ str ]
	html: Optional[ str ]
	text: Optional[ str ]
	source_url: Optional[ str ]
	source_html: Optional[ str ]
	selected_methods: Optional[ List[ str ] ]
	re_tag: Optional[ Pattern ]
	re_ws: Optional[ Pattern ]
	response: Optional[ Response ]
	result: Optional[ Result ]
	headers: Optional[ Dict[ str, Any ] ]
	timeout: Optional[ int ]
	
	def __init__( self ) -> None:
		"""Initialize HTTP and HTML extraction state.

		Purpose:
		    Configure the ten-second timeout, compiled tag and whitespace patterns, user-agent and Accept headers, and empty response and extraction state. No network request is issued.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.timeout = 10
		self.re_tag = re.compile( r'<[^>]+>' )
		self.re_ws = re.compile( r'\s+' )
		self.url = None
		self.html = None
		self.text = None
		self.source_url = None
		self.source_html = None
		self.selected_methods = None
		self.response = None
		self.result = None
		self.soup = None
		self.headers = { }
		self.agents = cfg.AGENTS
		
		self.headers[ 'User-Agent' ] = self.agents
		self.headers[ 'Accept' ] = ('text/html,application/xhtml+xml,application/xml;q=0.9,'
		                            '*/*;q=0.8')
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed retrieval and extraction members.

		Purpose:
		    Provide the explicit member list used by dir(), including HTTP retrieval and HTML extraction methods.

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'agents', 'url', 'html', 'text', 'source_url', 'source_html', 'selected_methods',
				'timeout', 'headers', 'response', 'result', 'soup', 're_tag', 're_ws', 'fetch',
				'html_to_text', 'coerce_items', 'extract_title', 'truncate_text', 'normalize_url',
				'same_domain', 'extract_links', 'extract_structured_data', 'scrape_headings',
				'scrape_paragraphs', 'scrape_lists', 'scrape_tables', 'scrape_articles',
				'scrape_sections', 'scrape_divisions', 'scrape_blockquotes', 'scrape_hyperlinks',
				'scrape_images', 'create_schema' ]
	
	def fetch( self, url: str, time: int=10 ) -> Result | None:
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
		try:

			throw_if( 'url', url )

			self.url = url

			throw_if( 'time', time )
			self.timeout = time
			self.response = requests.get( url=self.url, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.html = self.response.text or ''
			self.soup = BeautifulSoup( self.html, 'html.parser' )
			self.result = Result( self.response )
			
			return self.result
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'fetch( self, url: str, time: int=10 ) -> Result | None'
			Logger( ).write( exception )
			raise exception
	
	def html_to_text( self, html: str ) -> str:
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
		try:
			throw_if( 'html', html )
			self.source_html = html
			self.text = re.sub( r'<script[\s\S]*?</script>', ' ', self.source_html,
				flags=re.IGNORECASE )
			self.text = re.sub( r'<style[\s\S]*?</style>', ' ', self.text, flags=re.IGNORECASE )
			self.text = re.sub( r'</?(p|div|br|li|h[1-6]|section|article|blockquote)[^>]*>', '\n',
				self.text, flags=re.IGNORECASE )
			self.text = re.sub( self.re_tag, ' ', self.text )
			self.text = re.sub( self.re_ws, ' ', self.text ).strip( )
			
			return self.text
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'html_to_text( self, html: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def coerce_items( self, value: Any ) -> List[ str ]:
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
	
	def extract_title( self, html: str ) -> str:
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
		try:
			throw_if( 'html', html )
			self.source_html = html
			self.soup = BeautifulSoup( self.source_html, 'html.parser' )
			if self.soup.title and self.soup.title.string:
				return re.sub( r'\s+', ' ', self.soup.title.string ).strip( )
			
			match = re.search( r'<title[^>]*>(.*?)</title>', self.source_html, 
				flags=re.IGNORECASE | re.DOTALL )
			
			if not match:
				return ''
			
			return re.sub( r'\s+', ' ', match.group( 1 ) ).strip( )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'extract_title( self, html: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def truncate_text( self, text: str, limit: int=12000 ) -> str:
		"""Limit text to a character count.

		Purpose:
		    Return the original text when it fits; otherwise slice to the requested count and append a truncation marker.

		Args:
		    text (str): Nonblank text to shorten.
		    limit (int): Requested character count before the marker. Defaults to 12000.

		Returns:
		    str: Original or truncated text with a marker when shortened.

		Raises:
		    Error: Raised when validation or truncation fails.
		"""
		try:

			throw_if( 'limit', limit )

			throw_if( 'text', text )
			self.text = text
			self.limit = limit
			if len( self.text ) <= self.limit:
				return self.text
			
			return self.text[ : self.limit ] + '\n\n... [truncated]'
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'truncate_text( self, text: str, limit: int=12000 ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def normalize_url( self, base_url: str, href: str ) -> str:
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
			self.source_url = base_url.strip( )
			self.href = href.strip( )
			if self.href.startswith( ('mailto:', 'tel:', 'javascript:', '#') ):
				return ''
			
			self.absolute_url = urllib.parse.urljoin( self.source_url, self.href )
			self.parsed_url = urllib.parse.urlparse( self.absolute_url )
			if self.parsed_url.scheme not in ('http', 'https'):
				return ''
			
			if not self.parsed_url.netloc:
				return ''
			
			self.normalized_path = self.parsed_url.path or '/'
			self.normalized_url = self.parsed_url._replace( path=self.normalized_path,
				fragment='' )
			
			return self.normalized_url.geturl( )
		
		except Exception:
			return ''
	
	def same_domain( self, left_url: str, right_url: str ) -> bool:
		"""Compare the network locations of two URLs.

		Purpose:
		    Compare parsed network locations case-insensitively; ports remain part of the comparison.

		Args:
		    left_url (str): First URL.
		    right_url (str): Second URL.

		Returns:
		    bool: True when both have the same nonempty network location; otherwise False, including errors.
		"""
		try:
			throw_if( 'left_url', left_url )
			throw_if( 'right_url', right_url )
			self.left_url = left_url.strip( )
			self.right_url = right_url.strip( )
			self.left_host = urllib.parse.urlparse( self.left_url ).netloc.lower( )
			self.right_host = urllib.parse.urlparse( self.right_url ).netloc.lower( )
			
			return self.left_host != '' and self.left_host == self.right_host
		
		except Exception:
			return False
	
	def extract_links( self, base_url: str, html: str ) -> List[ str ]:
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
		try:
			throw_if( 'base_url', base_url )
			throw_if( 'html', html )
			self.source_url = base_url.strip( )
			self.source_html = html
			self.soup = BeautifulSoup( self.source_html, 'html.parser' )
			self.results = [ ]
			self.seen = set( )
			for tag in self.soup.find_all( 'a', href=True ):
				self.candidate = self.normalize_url( self.source_url, tag.get( 'href', '' ) )
				if self.candidate and self.candidate not in self.seen:
					self.seen.add( self.candidate )
					self.results.append( self.candidate )
			
			return self.results
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'extract_links( self, base_url: str, html: str ) -> List[ str ]'
			Logger( ).write( exception )
			raise exception
	
	def extract_structured_data( self, url: str, html: str,
			selected_methods: Optional[ List[ str ] ]=None ) -> Dict[ str, List[ str ] ]:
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
		try:
			throw_if( 'url', url )
			throw_if( 'html', html )
			self.source_url = url.strip( )
			self.source_html = html
			self.selected_methods = selected_methods or [ ]
			self.results = { }
			self.soup = BeautifulSoup( self.source_html, 'html.parser' )
			self.registry = { 'scrape_headings': ('Headings',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in
							self.soup.find_all( [ 'h1', 'h2', 'h3', 'h4', 'h5', 'h6' ] ) if
							tag.get_text( ' ', strip=True ) ]), 'scrape_paragraphs': ('Paragraphs',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in self.soup.find_all( 'p' )
							if tag.get_text( ' ', strip=True ) ]), 'scrape_lists': ('Lists',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in self.soup.find_all( 'li' )
							if tag.get_text( ' ', strip=True ) ]), 'scrape_tables': ('Tables',
					lambda: [ cell.get_text( ' ', strip=True ) for table in
							self.soup.find_all( 'table' ) for row in table.find_all( 'tr' ) for
							cell
							in row.find_all( [ 'td', 'th' ] ) if
							cell.get_text( ' ', strip=True ) ]), 'scrape_articles': ('Articles',
					lambda: [ tag.get_text( ' ', strip=True ) for tag in
							self.soup.find_all( 'article' ) if tag.get_text( ' ', strip=True ) ]),
					'scrape_sections': ('Sections',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									self.soup.find_all( 'section' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_divisions': ('Divisions',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									self.soup.find_all( 'div' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_blockquotes': ('Blockquotes',
							lambda: [ tag.get_text( ' ', strip=True ) for tag in
									self.soup.find_all( 'blockquote' ) if
									tag.get_text( ' ', strip=True ) ]),
					'scrape_hyperlinks': ('Hyperlinks',
							lambda: [ self.normalize_url( self.source_url, tag.get( 'href', '' ) )
									for tag in self.soup.find_all( 'a', href=True ) if
									self.normalize_url( self.source_url, tag.get( 'href',
										'' ) ) ]),
					'scrape_images': ('Images',
							lambda: [ self.normalize_url( self.source_url, tag.get( 'src', '' ) )
									for tag in self.soup.find_all( 'img', src=True ) if
									self.normalize_url( self.source_url, tag.get( 'src', '' ) ) ]),}
			
			for self.method_name in self.selected_methods:
				if self.method_name not in self.registry:
					continue
				
				self.label, self.extractor = self.registry[ self.method_name ]
				self.values = self.coerce_items( self.extractor( ) )
				self.deduped = [ ]
				self.seen = set( )
				for self.value in self.values:
					if self.value not in self.seen:
						self.seen.add( self.value )
						self.deduped.append( self.value )
				
				self.results[ self.label ] = self.deduped
			
			return self.results
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'extract_structured_data( self, **args ) -> Dict[ str, List[ str ] ]'
			Logger( ).write( exception )
			raise exception
	
	def scrape_paragraphs( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url, 
				self.html or '', ['scrape_paragraphs' ] ).get( 'Paragraphs', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_paragraphs( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_lists( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url,
				self.html or '', [ 'scrape_lists' ] ).get( 'Lists', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_lists( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_tables( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url, self.html or '',
				[ 'scrape_tables' ] ).get( 'Tables', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_tables( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_articles( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url,
				self.html or '', [ 'scrape_articles' ] ).get( 'Articles', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_articles( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_headings( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url, self.html or '',
				[ 'scrape_headings' ] ).get( 'Headings', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_headings( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_divisions( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url, self.html or '',
				[ 'scrape_divisions' ] ).get( 'Divisions', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_divisions( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_sections( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url, self.html or '',
				[ 'scrape_sections' ] ).get( 'Sections', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_sections( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_blockquotes( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url,
				self.html or '', [ 'scrape_blockquotes' ] ).get( 'Blockquotes', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_blockquotes( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_hyperlinks( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url,
				self.html or '', [ 'scrape_hyperlinks' ] ).get( 'Hyperlinks', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_hyperlinks( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def scrape_images( self, uri: str ) -> List[ str ] | None:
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
		try:
			throw_if( 'uri', uri )
			self.url = uri.strip( )
			self.fetch( self.url, time=self.timeout or 10 )
			return self.extract_structured_data( self.url,
				self.html or '', [ 'scrape_images' ] ).get( 'Images', [ ] )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'scrape_images( self, uri: str ) -> List[ str ] | None'
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible tool schema with a service-qualified description, object properties, and required parameter names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Nonempty parameter-property definitions.
		    required (list[str]): Nonempty list of required argument names.

		Returns:
		    Dict[str, Any]: Function name, description, and nested parameter schema.

		Raises:
		    Error: Raised when required inputs are missing or schema construction fails.
		"""
		try:
			throw_if( 'function', function )
			throw_if( 'tool', tool )
			throw_if( 'description', description )
			throw_if( 'parameters', parameters )
			throw_if( 'required', required )
			return { 'name': function.strip( ),
					'description': (f'{description.strip( )} This function uses the '
					                f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required, } }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebFetcher'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception

class WebCrawler( WebFetcher ):
	"""HTTP and browser-based web crawler.

	Purpose:
	    Extends WebFetcher with optional Playwright rendering, per-page extraction, and breadth-first link traversal governed by page and depth limits.

	Attributes:
	    use_playwright (Optional[bool]): Whether browser rendering is enabled.
	    browser_context (Optional[Any]): Reserved browser context state, initialized to None.
	    raw_url (Optional[str]): URL supplied to browser retrieval.
	    raw_html (Optional[str]): HTML returned by browser rendering.
	    pages (Optional[List[Dict[str, Any]]]): Page dictionaries from the latest crawl.
	    summary (Optional[Dict[str, Any]]): Latest traversal statistics and configuration.
	    response (Optional[Response]): Inherited HTTP response state.
	    headers (Optional[Dict[str, Any]]): Inherited or replacement HTTP headers.
	"""
	use_playwright: Optional[ bool ]
	browser_context: Optional[ Any ]
	raw_url: Optional[ str ]
	raw_html: Optional[ str ]
	pages: Optional[ List[ Dict[ str, Any ] ] ]
	summary: Optional[ Dict[ str, Any ] ]
	
	def __init__( self, headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> None:
		"""Initialize crawler configuration.

		Purpose:
		    Initialize inherited HTTP and extraction state, configure optional browser rendering, and initialize page and summary collections.

		Args:
		    headers (Optional[Dict[str, str]]): Replacement HTTP headers. Defaults to None to retain inherited headers; a missing User-Agent is supplied from configuration.
		    use_playwright (bool): Enable Chromium rendering instead of HTTP retrieval. Defaults to False.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.browser_context = None
		self.raw_url = None
		self.raw_html = None
		self.response = None
		self.pages = [ ]
		self.summary = { }
		self.use_playwright = use_playwright
		if headers is not None:
			self.headers = headers
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = cfg.AGENTS
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed crawler members.

		Purpose:
		    Provide the explicit member list used by dir(), including inherited extraction helpers and crawler operations.

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'use_playwright', 'browser_context', 'raw_url', 'raw_html', 'pages', 'summary',
				'fetch', 'html_to_text', 'coerce_items', 'extract_title', 'truncate_text',
				'normalize_url', 'same_domain', 'extract_links', 'extract_structured_data',
				'render_with_playwright', 'scrape_page', 'crawl' ]
	
	def fetch( self, url: str, time: int=10 ) -> Result | None:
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
		try:
			throw_if( 'url', url )
			if self.use_playwright:
				self.url = url.strip( )

				throw_if( 'time', time )
				self.timeout = time
				self.raw_url = self.url
				self.raw_html = self.render_with_playwright( self.url, timeout=self.timeout )
				self.html = self.raw_html or ''
				self.soup = BeautifulSoup( self.html, 'html.parser' )
				return None
			
			return super( ).fetch( url=url, time=time )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebCrawler'
			exception.method = 'fetch( self, url: str, time: int=10 ) -> Result | None'
			Logger( ).write( exception )
			raise exception
	
	def render_with_playwright( self, url: str, timeout: int=15 ) -> str:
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
		try:


			throw_if( 'url', url )

			throw_if( 'timeout', timeout )

			self.url = url
			self.timeout = timeout
			with sync_playwright( ) as p:
				browser = p.chromium.launch( )
				page = browser.new_page( )
				page.goto( self.url, timeout=self.timeout * 1000 )
				page.wait_for_load_state( 'networkidle', timeout=self.timeout * 1000 )
				html = page.content( )
				browser.close( )
				return html
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebCrawler'
			exception.method = 'render_with_playwright( self, url: str, timeout: int=15 ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def scrape_page( self, url: str, include_title: bool=True, include_basic_text: bool=True,
			include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None,
			request_timeout: int=10, max_bytes: int=1000000 ) -> Dict[ str, Any ]:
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
		page_result: Dict[ str, Any ] = { 'url': url, 'status_code': None, 'encoding': None,
				'title': '', 'plain_text': '', 'raw_html': '', 'links_discovered': [ ], 'data': { },
				'errors': [ ], 'content_bytes': 0, 'truncated_by_max_bytes': False, }
		
		try:
			throw_if( 'include_title', include_title )
			throw_if( 'include_basic_text', include_basic_text )
			throw_if( 'include_raw_html', include_raw_html )
			methods = selected_methods or [ ]
			self.fetch( url=url, time=request_timeout )
			raw_html = self.html or ''
			if self.response is not None:
				page_result[ 'status_code' ] = self.response.status_code
				page_result[ 'encoding' ] = self.response.encoding
			else:
				page_result[ 'status_code' ] = 200
				page_result[ 'encoding' ] = 'rendered'
			raw_bytes = raw_html.encode( 'utf-8', errors='ignore' )
			page_result[ 'content_bytes' ] = len( raw_bytes )
			if max_bytes > 0 and len( raw_bytes ) > max_bytes:
				raw_html = raw_bytes[ : max_bytes ].decode( 'utf-8', errors='ignore' )
				page_result[ 'truncated_by_max_bytes' ] = True
				page_result[ 'errors' ].append(
					f'Response exceeded max bytes and was truncated to {max_bytes} bytes.' )
			
			page_result[ 'links_discovered' ] = self.extract_links( url, raw_html )
			if include_title:
				page_result[ 'title' ] = self.extract_title( raw_html )
			
			if include_basic_text:
				try:
					page_result[ 'plain_text' ] = self.html_to_text( raw_html ) or ''
				except Exception as exc:
					page_result[ 'errors' ].append( f'Basic Text: {str( exc )}' )
			
			if include_raw_html:
				page_result[ 'raw_html' ] = raw_html
			
			page_result[ 'data' ] = self.extract_structured_data( url=url, html=raw_html,
				selected_methods=methods )
			return page_result
		except Exception as exc:
			page_result[ 'errors' ].append( f'Fetch: {str( exc )}' )
			return page_result
	
	def crawl( self, seed_url: str, include_title: bool=True, include_basic_text: bool=True,
			include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None,
			recursive: bool=False, max_depth: int=1, max_pages: int=10,
			same_domain_only: bool=True, request_timeout: int=10,
			delay_seconds: float=0.25, max_bytes: int=1000000 ) -> Dict[ str, Any ]:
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
		try:
			throw_if( 'include_title', include_title )
			throw_if( 'include_basic_text', include_basic_text )
			throw_if( 'include_raw_html', include_raw_html )
			throw_if( 'recursive', recursive )
			throw_if( 'same_domain_only', same_domain_only )
			throw_if( 'seed_url', seed_url )
			started_at = dt.datetime.now( )
			normalized_seed = self.normalize_url( seed_url, seed_url )
			if not normalized_seed:
				raise ValueError( 'A valid absolute URL is required.' )
			
			methods = selected_methods or [ ]
			queue: List[ Tuple[ str, int ] ] = [ (normalized_seed, 0) ]
			visited: set[ str ] = set( )
			enqueued: set[ str ] = { normalized_seed }
			skipped_urls: List[ str ] = [ ]
			pages: List[ Dict[ str, Any ] ] = [ ]
			index = 0
			while index < len( queue ) and len( pages ) < max_pages:
				current_url, depth = queue[ index ]
				index += 1
				if current_url in visited:
					continue
				visited.add( current_url )
				page_result = self.scrape_page( url=current_url, include_title=include_title,
					include_basic_text=include_basic_text, include_raw_html=include_raw_html,
					selected_methods=methods, request_timeout=request_timeout,
					max_bytes=max_bytes )
				
				page_result[ 'depth' ] = depth
				pages.append( page_result )
				if delay_seconds > 0 and index < len( queue ):
					time.sleep( delay_seconds )
				
				if not recursive:
					continue
				
				if depth >= max_depth:
					continue
				
				discovered_links = page_result.get( 'links_discovered', [ ] ) or [ ]
				for next_url in discovered_links:
					if len( pages ) + (len( queue ) - index) >= max_pages:
						break
					
					if not next_url or next_url in visited or next_url in enqueued:
						continue
					
					if same_domain_only and not self.same_domain( normalized_seed, next_url ):
						skipped_urls.append( next_url )
						continue
					
					queue.append( (next_url, depth + 1) )
					enqueued.add( next_url )
			
			finished_at = dt.datetime.now( )
			error_count = sum( len( page.get( 'errors', [ ] ) or [ ] ) for page in pages )
			total_bytes = sum( page.get( 'content_bytes', 0 ) or 0 for page in pages )
			self.pages = pages
			self.summary = { 'mode': 'recursive' if recursive else 'single-page',
					'seed_url': normalized_seed, 'pages_processed': len( pages ),
					'pages_visited': len( visited ), 'pages_skipped': len( skipped_urls ),
					'pages_enqueued_remaining': max( 0, len( queue ) - index ),
					'errors': error_count, 'total_content_bytes': total_bytes,
					'recursive_requested': recursive, 'max_depth': max_depth,
					'max_pages': max_pages, 'same_domain_only': same_domain_only,
					'request_timeout': request_timeout,
					'delay_seconds': delay_seconds, 'max_bytes_per_page': (
						max_bytes ),
					'use_playwright': self.use_playwright,
					'started_at': started_at.isoformat( ), 'finished_at': finished_at.isoformat( ),
					'elapsed_seconds': round( (finished_at - started_at).total_seconds( ), 3 ),
					'visited_urls': list( visited ), 'skipped_urls': skipped_urls, }
			
			return { 'pages': self.pages, 'summary': self.summary }
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'WebCrawler'
			exception.method = 'crawl( self, **args ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
