"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                crawl.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='crawl.py' company='Terry D. Eppler'>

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
    crawl.py — WebCrawler skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
import re
import time
import urllib.parse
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

def crawl( seed_url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, recursive: bool=False, max_depth: int=1, max_pages: int=10, same_domain_only: bool=True, request_timeout: int=10, delay_seconds: float=0.25, max_bytes: int=1000000 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> Dict[ str, Any ]:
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
	    Exception: Raised when crawl setup or traversal fails; individual page failures are recorded in page results.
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

	def scrape_page( url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, request_timeout: int=10, max_bytes: int=1000000 ) -> Dict[ str, Any ]:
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
			fetch( url=url, time=request_timeout )
			raw_html = state.html or ''
			if state.response is not None:
				page_result[ 'status_code' ] = state.response.status_code
				page_result[ 'encoding' ] = state.response.encoding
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

			page_result[ 'links_discovered' ] = extract_links( url, raw_html )
			if include_title:
				page_result[ 'title' ] = extract_title( raw_html )

			if include_basic_text:
				try:
					page_result[ 'plain_text' ] = html_to_text( raw_html ) or ''
				except Exception as exc:
					page_result[ 'errors' ].append( f'Basic Text: {str( exc )}' )

			if include_raw_html:
				page_result[ 'raw_html' ] = raw_html

			page_result[ 'data' ] = extract_structured_data( url=url, html=raw_html,
				selected_methods=methods )
			return page_result
		except Exception as exc:
			page_result[ 'errors' ].append( f'Fetch: {str( exc )}' )
			return page_result

	def fetch( url: str, time: int=10 ) -> Result | None:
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

	def extract_links( base_url: str, html: str ) -> List[ str ]:
		"""Extract unique page hyperlinks.

		Purpose:
		    Parse anchor elements, resolve their references, and retain valid distinct URLs in discovery order.

		Args:
		    base_url (str): Base URL for resolving links.
		    html (str): Nonblank HTML content.

		Returns:
		    List[str]: Unique absolute HTTP or HTTPS hyperlinks.

		Raises:
		    Exception: Raised when validation or extraction fails.
		"""
		try:
			throw_if( 'base_url', base_url )
			throw_if( 'html', html )
			state.source_url = base_url.strip( )
			state.source_html = html
			state.soup = BeautifulSoup( state.source_html, 'html.parser' )
			state.results = [ ]
			state.seen = set( )
			for tag in state.soup.find_all( 'a', href=True ):
				state.candidate = normalize_url( state.source_url, tag.get( 'href', '' ) )
				if state.candidate and state.candidate not in state.seen:
					state.seen.add( state.candidate )
					state.results.append( state.candidate )

			return state.results

		except Exception as exc:
			raise

	def extract_title( html: str ) -> str:
		"""Extract the HTML page title.

		Purpose:
		    Read the title through BeautifulSoup, falling back to a regular-expression search, and collapse whitespace.

		Args:
		    html (str): Nonblank HTML content.

		Returns:
		    str: Normalized title, or an empty string when absent.

		Raises:
		    Exception: Raised when validation or title extraction fails.
		"""
		try:
			throw_if( 'html', html )
			state.source_html = html
			state.soup = BeautifulSoup( state.source_html, 'html.parser' )
			if state.soup.title and state.soup.title.string:
				return re.sub( r'\s+', ' ', state.soup.title.string ).strip( )

			match = re.search( r'<title[^>]*>(.*?)</title>', state.source_html, 
				flags=re.IGNORECASE | re.DOTALL )

			if not match:
				return ''

			return re.sub( r'\s+', ' ', match.group( 1 ) ).strip( )

		except Exception as exc:
			raise

	def html_to_text( html: str ) -> str:
		"""Convert HTML into plain text.

		Purpose:
		    Remove script and style blocks, strip markup, and collapse whitespace, storing the resulting text.

		Args:
		    html (str): Nonblank HTML content.

		Returns:
		    str: Extracted text with whitespace collapsed.

		Raises:
		    Exception: Raised when validation or text conversion fails.
		"""
		try:
			throw_if( 'html', html )
			state.source_html = html
			state.text = re.sub( r'<script[\s\S]*?</script>', ' ', state.source_html,
				flags=re.IGNORECASE )
			state.text = re.sub( r'<style[\s\S]*?</style>', ' ', state.text, flags=re.IGNORECASE )
			state.text = re.sub( r'</?(p|div|br|li|h[1-6]|section|article|blockquote)[^>]*>', '\n',
				state.text, flags=re.IGNORECASE )
			state.text = re.sub( state.re_tag, ' ', state.text )
			state.text = re.sub( state.re_ws, ' ', state.text ).strip( )

			return state.text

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

	def same_domain( left_url: str, right_url: str ) -> bool:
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
			state.left_url = left_url.strip( )
			state.right_url = right_url.strip( )
			state.left_host = urllib.parse.urlparse( state.left_url ).netloc.lower( )
			state.right_host = urllib.parse.urlparse( state.right_url ).netloc.lower( )

			return state.left_host != '' and state.left_host == state.right_host

		except Exception:
			return False

	try:
		throw_if( 'include_title', include_title )
		throw_if( 'include_basic_text', include_basic_text )
		throw_if( 'include_raw_html', include_raw_html )
		throw_if( 'recursive', recursive )
		throw_if( 'same_domain_only', same_domain_only )
		throw_if( 'seed_url', seed_url )
		started_at = dt.datetime.now( )
		normalized_seed = normalize_url( seed_url, seed_url )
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
			page_result = scrape_page( url=current_url, include_title=include_title,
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

				if same_domain_only and not same_domain( normalized_seed, next_url ):
					skipped_urls.append( next_url )
					continue

				queue.append( (next_url, depth + 1) )
				enqueued.add( next_url )

		finished_at = dt.datetime.now( )
		error_count = sum( len( page.get( 'errors', [ ] ) or [ ] ) for page in pages )
		total_bytes = sum( page.get( 'content_bytes', 0 ) or 0 for page in pages )
		state.pages = pages
		state.summary = { 'mode': 'recursive' if recursive else 'single-page',
				'seed_url': normalized_seed, 'pages_processed': len( pages ),
				'pages_visited': len( visited ), 'pages_skipped': len( skipped_urls ),
				'pages_enqueued_remaining': max( 0, len( queue ) - index ),
				'errors': error_count, 'total_content_bytes': total_bytes,
				'recursive_requested': recursive, 'max_depth': max_depth,
				'max_pages': max_pages, 'same_domain_only': same_domain_only,
				'request_timeout': request_timeout,
				'delay_seconds': delay_seconds, 'max_bytes_per_page': (
					max_bytes ),
				'use_playwright': state.use_playwright,
				'started_at': started_at.isoformat( ), 'finished_at': finished_at.isoformat( ),
				'elapsed_seconds': round( (finished_at - started_at).total_seconds( ), 3 ),
				'visited_urls': list( visited ), 'skipped_urls': skipped_urls, }

		return { 'pages': state.pages, 'summary': state.summary }
	except Exception as exc:
		raise
