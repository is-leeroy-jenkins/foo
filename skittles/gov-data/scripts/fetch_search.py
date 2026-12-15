"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_search.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_search.py' company='Terry D. Eppler'>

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
    fetch_search.py — GovData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_search( query: str, page_size: int=10, offset_mark: str='*', sort_field: str = 'score', sort_order: str='DESC', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search GovInfo publications.

	Purpose:
	    Validate query, paging and sorting options, submit a JSON POST to the search endpoint,
	    and package the decoded response.

	Args:
	    query (str): Nonblank GovInfo search expression.
	    page_size (int): Requested page size from 1 through 1000. Defaults to 10.
	    offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
	    sort_field (str): score or lastModified. Defaults to 'score'.
	    sort_order (str): ASC or DESC. Defaults to 'DESC'.
	    time (int): Request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
	        and decoded provider data.

	Raises:
	    Exception: Raised when argument validation, provider retrieval, or response processing
	        fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'GOVINFO_API_KEY' )
	state.base_url = 'https://api.govinfo.gov'
	state.url = None
	state.params = { }
	state.payload = { }
	state.result = { }
	state.mode = 'search'
	state.query = ''
	state.page_size = 10
	state.offset_mark = '*'
	state.sort_field = 'score'
	state.sort_order = 'DESC'
	state.package_id = ''
	state.collection = ''
	state.start_date = ''
	state.response = None
	state.headers = { 'Accept': 'application/json', 'Content-Type': 'application/json',
			'User-Agent': 'Mozilla/5.0 (compatible; Skittles/1.0)' }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	def validate_page_size( page_size: int ) -> int:
		"""Validate the requested page size.

		Purpose:
		    Check the requested page size against the inclusive range from 1 to 1000.

		Args:
		    page_size (int): Requested page size, from 1 through 1000.

		Returns:
		    int: Original accepted page size.

		Raises:
		    Exception: Raised when the page size is missing or outside the range.
		"""
		try:


			throw_if( 'page_size', page_size )

			if page_size < 1 or page_size > 1000:
				raise ValueError( 'page_size must be between 1 and 1000.' )

			return page_size

		except Exception as e:
			raise

	def validate_sort_field( sort_field: str ) -> str:
		"""Validate a GovInfo search sort field.

		Purpose:
		    Accept only score or lastModified.

		Args:
		    sort_field (str): score or lastModified.

		Returns:
		    str: Original accepted sort field.

		Raises:
		    Exception: Raised when the field is missing or unsupported.
		"""
		try:
			throw_if( 'sort_field', sort_field )
			value = sort_field
			allowed = { 'score', 'lastModified' }

			if value not in allowed:
				raise ValueError( "Unsupported sort field. Use 'score' or 'lastModified'." )

			return value

		except Exception as e:
			raise

	def validate_sort_order( sort_order: str ) -> str:
		"""Validate a GovInfo search sort direction.

		Purpose:
		    Accept only ASC or DESC.

		Args:
		    sort_order (str): ASC or DESC.

		Returns:
		    str: Original accepted sort direction.

		Raises:
		    Exception: Raised when the direction is missing or unsupported.
		"""
		try:
			throw_if( 'sort_order', sort_order )
			value = sort_order
			allowed = { 'ASC', 'DESC' }

			if value not in allowed:
				raise ValueError( "Unsupported sort order. Use 'ASC' or 'DESC'." )

			return value

		except Exception as e:
			raise

	try:
		throw_if( 'query', query )
		throw_if( 'offset_mark', offset_mark )


		state.mode = 'search'
		state.query = query
		state.page_size = validate_page_size( page_size )
		state.offset_mark = offset_mark
		state.sort_field = validate_sort_field( sort_field )
		state.sort_order = validate_sort_order( sort_order )
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.base_url}/search'
		state.params = { 'api_key': state.api_key }
		state.payload = { 'query': state.query, 'pageSize': state.page_size,
				'offsetMark': state.offset_mark,
				'sorts': [ { 'field': state.sort_field, 'sortOrder': state.sort_order } ] }

		state.response = requests.post( url=state.url, params=state.params, json=state.payload,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )

		state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'api_key' },
				'payload': state.payload, 'data': state.response.json( ) }

		return state.result

	except Exception as e:
		raise
