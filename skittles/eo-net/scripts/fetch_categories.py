"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_categories.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_categories.py' company='Terry D. Eppler'>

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
    fetch_categories.py — EoNet skill tool.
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

def fetch_categories( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve EONET event categories.

	Purpose:
	    Request the categories endpoint without filters and package shaped category metadata.

	Args:
	    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	        Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	        provider data.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://eonet.gsfc.nasa.gov/api/v3'
	state.mode = 'events'
	state.endpoint = None
	state.source = ''
	state.category = ''
	state.status = 'open'
	state.limit = 25
	state.days = 30
	state.start_date = ''
	state.end_date = ''
	state.bbox = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an EONET API request.

		Purpose:
		    Validate endpoint, optional parameter dictionary and positive integer timeout; omit None
		    and blank strings, issue a GET request, reject provider errors, and require the
		    endpoint-specific list of dictionaries.

		Args:
		    endpoint (str): events or categories.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			state.endpoint = validate_endpoint( endpoint )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }


			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'EONET returned an invalid JSON object.' )
			if state.payload.get( 'error' ) or state.payload.get( 'errors' ):
				raise ValueError( 'EONET reported a provider error.' )
			record_key = 'events' if state.endpoint == 'events' else 'categories'
			if not isinstance( state.payload.get( record_key ), list ) or any( not isinstance( item, dict ) for item in state.payload[ record_key ] ):
				raise ValueError( 'EONET returned an invalid record collection.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
		"""Validate an EONET endpoint.

		Purpose:
		    Trim and lowercase the endpoint, then accept only events or categories.

		Args:
		    endpoint (str): events or categories.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			value = endpoint.strip( ).lower( )
			allowed = { 'events', 'categories' }

			if value not in allowed:
				raise ValueError( "endpoint must be 'events' or 'categories'." )

			return value

		except Exception as e:
			raise

	def shape_category_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape EONET category records.

		Purpose:
		    Extract category identifier, title, description, and link.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented category metadata rows.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
						'Description': item.get( 'description', '' ),
						'Link': item.get( 'link', '' ) } )

			return rows

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped provider records.

		Purpose:
		    Combine the retained operation and request metadata with row summary statistics, shaped
		    rows, and the raw response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped EONET records.

		Purpose:
		    Count rows, count rows with open status, and retain the first title and categories.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, open_count, first_title, and first_categories.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			open_count = 0
			first_title = ''
			first_categories = ''

			for row in rows or [ ]:
				if str( row.get( 'Status', '' ) ).lower( ) == 'open':
					open_count += 1

			if rows:
				first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
				first_categories = str( rows[ 0 ].get( 'Categories', '' ) or '' )

			return { 'count': count, 'open_count': open_count, 'first_title': first_title,
					'first_categories': first_categories }

		except Exception as e:
			raise

	try:


		state.mode = 'categories'
		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='categories', params={ }, time=state.timeout )

		records = (
				state.payload.get( 'categories', [ ] ) if isinstance( state.payload, dict ) else
				[ ])
		rows = shape_category_rows( records )

		return package_response( rows )

	except Exception as e:
		raise
