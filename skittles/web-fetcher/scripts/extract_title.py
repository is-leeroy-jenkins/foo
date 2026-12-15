"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                extract_title.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='extract_title.py' company='Terry D. Eppler'>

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
    extract_title.py — WebFetcher skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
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
