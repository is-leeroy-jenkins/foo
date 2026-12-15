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

import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from bs4 import BeautifulSoup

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
