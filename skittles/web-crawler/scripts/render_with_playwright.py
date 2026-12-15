"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                render_with_playwright.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='render_with_playwright.py' company='Terry D. Eppler'>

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
    render_with_playwright.py — WebCrawler skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
from typing import Any, Dict, Optional, Pattern, List, Tuple
from playwright.sync_api import sync_playwright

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

def render_with_playwright( url: str, timeout: int=15 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> str:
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
