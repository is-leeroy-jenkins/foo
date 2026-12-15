"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                extract_links.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='extract_links.py' company='Terry D. Eppler'>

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
    extract_links.py — WebFetcher skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
from bs4 import BeautifulSoup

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
