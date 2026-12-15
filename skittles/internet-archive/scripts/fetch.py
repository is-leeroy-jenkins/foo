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
    fetch.py — InternetArchive skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch( keywords: str, fields: List[ str ] | None = None, rows: int=10, page: int=1, sort: str='downloads desc', media_type: str='', collection: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search Internet Archive metadata.

	Purpose:
	    Validate paging, select default or caller-supplied fields, construct the search
	    expression, request JSON, and return it with operation metadata.

	Args:
	    keywords (str): Nonblank Internet Archive search expression.
	    fields (List[str] | None): Nonempty list of metadata fields; defaults to None to use
	        instance defaults.
	    rows (int): Records per page from 1 through 100. Defaults to 10.
	    page (int): One-based page number of at least 1. Defaults to 1.
	    sort (str): Provider sort expression. Defaults to 'downloads desc'.
	    media_type (str): Optional media-type filter. Defaults to an empty string.
	    collection (str): Optional collection filter. Defaults to an empty string.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Advanced-search mode, endpoint URL, request parameters, and decoded JSON
	        data.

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
	state.url = 'https://archive.org/advancedsearch.php'
	state.headers = { }
	state.timeout = 20
	state.keywords = ''
	state.params = { }
	state.fields = [ 'identifier', 'title', 'creator', 'mediatype', 'collection', 'publicdate',
			'description' ]
	state.active_fields = state.fields
	state.rows = 10
	state.page = 1
	state.sort = 'downloads desc'
	state.media_type = ''
	state.collection = ''
	state.response = None
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'

	def validate_rows( rows: int ) -> int:
		"""Validate records per page.

		Purpose:
		    Enforce the inclusive range from 1 through 100.

		Args:
		    rows (int): Requested rows from 1 through 100.

		Returns:
		    int: Original accepted row count.

		Raises:
		    Exception: Raised when the row count is missing or outside the range.
		"""
		try:
			throw_if( 'rows', rows )
			if rows < 1 or rows > 100:
				raise ValueError( 'rows must be between 1 and 100.' )

			return rows

		except Exception as e:
			raise

	def validate_page( page: int ) -> int:
		"""Validate the result page.

		Purpose:
		    Require a page number of at least one.

		Args:
		    page (int): One-based result page.

		Returns:
		    int: Original accepted page number.

		Raises:
		    Exception: Raised when the page is missing or below one.
		"""
		try:

			throw_if( 'page', page )

			if page < 1:
				raise ValueError( 'page must be greater than or equal to 1.' )

			return page

		except Exception as e:
			raise

	def build_query( keywords: str, media_type: str='', collection: str='' ) -> str:
		"""Construct an advanced-search expression.

		Purpose:
		    Wrap the stripped keyword expression in parentheses and append nonblank media-type and
		    collection clauses using AND.

		Args:
		    keywords (str): Nonblank Internet Archive search expression.
		    media_type (str): Optional media-type filter. Defaults to an empty string.
		    collection (str): Optional collection filter. Defaults to an empty string.

		Returns:
		    str: Combined Internet Archive search expression.

		Raises:
		    Exception: Raised when validation or query construction fails.
		"""
		try:
			throw_if( 'keywords', keywords )

			parts: List[ str ] = [ f'({keywords.strip( )})' ]

			if media_type and media_type.strip( ):
				parts.append( f'AND mediatype:({media_type.strip( )})' )

			if collection and collection.strip( ):
				parts.append( f'AND collection:({collection.strip( )})' )

			return ' '.join( parts )

		except Exception as e:
			raise

	try:
		throw_if( 'keywords', keywords )
		state.keywords = keywords


		throw_if( 'time', time )
		state.timeout = time
		state.rows = validate_rows( rows )
		state.page = validate_page( page )
		state.sort = sort
		state.media_type = media_type
		state.collection = collection

		if fields is None:
			state.active_fields = state.fields
		else:
			throw_if( 'fields', fields )
			state.active_fields = fields

		query_text = build_query( keywords=state.keywords, media_type=state.media_type,
			collection=state.collection )

		state.params = { 'q': query_text, 'fl[]': state.active_fields, 'rows': state.rows,
				'page': state.page, 'sort[]': state.sort, 'output': 'json' }

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		payload = state.response.json( ) or { }

		return { 'mode': 'advanced_search', 'url': state.url, 'params': state.params,
				'data': payload }

	except Exception as exc:
		raise
