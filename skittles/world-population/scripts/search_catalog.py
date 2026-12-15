"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                search_catalog.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='search_catalog.py' company='Terry D. Eppler'>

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
    search_catalog.py — WorldPopulation skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import io
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests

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

def search_catalog( query: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search the configured WorldPop catalog.

	Purpose:
	    Validate nonblank search text and pagination, request the REST search path with q, page,
	    and page_size, and decode JSON or retain text.

	Args:
	    query (str): Nonblank catalog search text. Defaults to an empty string, which must be
	        replaced.
	    page (int): One-based page number. Defaults to 1.
	    page_size (int): Page size from 1 through 500. Defaults to 25.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	        response dictionary.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://www.worldpop.org/rest'
	state.stac_url = 'https://worldpop.github.io/worldpop-stac'
	state.mode = 'catalog'
	state.query_text = ''
	state.asset_path = ''
	state.page = 1
	state.page_size = 25
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json, text/html, text/plain, */*',
			'User-Agent': state.agents }

	def validate_page( page: int ) -> int:
		"""Validate a search page.

		Purpose:
		    Require a one-based page number of at least one.

		Args:
		    page (int): One-based search page.

		Returns:
		    int: Original accepted page number.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'page', page )

			if page < 1:
				raise ValueError( 'page must be greater than or equal to 1.' )

			return page

		except Exception as e:
			raise

	def validate_page_size( page_size: int ) -> int:
		"""Validate the search page size.

		Purpose:
		    Enforce the inclusive range from 1 through 500.

		Args:
		    page_size (int): Requested page size from 1 through 500.

		Returns:
		    int: Original accepted page size.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'page_size', page_size )

			if page_size < 1 or page_size > 500:
				raise ValueError( 'page_size must be between 1 and 500.' )

			return page_size

		except Exception as e:
			raise

	try:
		throw_if( 'query', query )


		state.mode = 'search'
		state.query_text = query
		state.page = validate_page( page )
		state.page_size = validate_page_size( page_size )
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.base_url}/search'
		state.params = { 'q': state.query_text, 'page': state.page, 'page_size': state.page_size }


		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		content_type = str( state.response.headers.get( 'Content-Type', '' ) ).lower( )

		if 'application/json' in content_type:
			state.payload = state.response.json( )
		else:
			state.payload = { 'text': state.response.text }

		state.result = { 'mode': state.mode, 'url': state.response.url, 'params': state.params,
				'data': state.payload }

		return state.result

	except Exception as e:
		raise
