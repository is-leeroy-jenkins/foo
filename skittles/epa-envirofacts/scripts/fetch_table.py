"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_table.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_table.py' company='Terry D. Eppler'>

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
    fetch_table.py — EnviroFacts skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
import time
import urllib.parse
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

def fetch_table( table_name: str, state_code: str='', facility_name: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a supported Envirofacts table.

	Purpose:
	    Build the encoded table path, retain descriptive filter parameters, retrieve records,
	    and shape and summarize the result.

	Args:
	    table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
	        uppercased.
	    state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
	        to an empty string.
	    facility_name (str): Optional facility-name filter. Defaults to an empty string.
	    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	        25.
	    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	        20.

	Returns:
	    Dict[str, Any]: Mode, table name, URL, descriptive parameters, summary, shaped rows, and
	        raw record list.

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
	state.base_url = 'https://data.epa.gov/efservice'
	state.mode = 'table'
	state.table_name = 'TRI_FACILITY'
	state.state_code = ''
	state.facility_name = ''
	state.limit = 25
	state.path = ''
	state.params = { }
	state.payload = [ ]
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def resolve_table_path( table_name: str, state_code: str='', facility_name: str='', limit: int=25 ) -> str:
		"""Construct an Envirofacts table query path.

		Purpose:
		    Validate table, state and limit, select STATE or STATE_ABBR according to the table,
		    append optional FACILITY_NAME and inclusive zero-based row bounds, and URL-encode each
		    segment.

		Args:
		    table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
		        uppercased.
		    state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
		        to an empty string.
		    facility_name (str): Optional facility-name filter. Defaults to an empty string.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.

		Returns:
		    str: Encoded relative table path ending in JSON.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.table_name = validate_table_name( table_name )
			state.state_code = validate_state_code( state_code )
			state.facility_name = ( facility_name or '' ).strip( )
			state.limit = validate_limit( limit )

			segments: List[ str ] = [ state.table_name ]

			if state.state_code:
				if state.table_name == 'EF_W_EMISSIONS_SOURCE_GHG':
					segments.extend( [ 'STATE', state.state_code ] )
				else:
					segments.extend( [ 'STATE_ABBR', state.state_code ] )

			if state.facility_name:
				if state.table_name == 'EF_W_EMISSIONS_SOURCE_GHG':
					segments.extend( [ 'FACILITY_NAME', state.facility_name ] )
				else:
					segments.extend( [ 'FACILITY_NAME', state.facility_name ] )

			segments.extend( [ 'ROWS', f'0:{state.limit - 1}', 'JSON' ] )

			state.path = '/'.join( [ urllib.parse.quote( str( segment ), safe='' ) for segment in
					segments ] )

			return state.path

		except Exception as e:
			raise

	def validate_table_name( table_name: str ) -> str:
		"""Validate an Envirofacts table name.

		Purpose:
		    Trim and uppercase the name and require one of the supported tables.

		Args:
		    table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
		        uppercased.

		Returns:
		    str: Normalized accepted table name.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'table_name', table_name )

			value = table_name.strip( ).upper( )
			allowed = { 'TRI_FACILITY', 'TRI_RELEASE', 'EF_W_EMISSIONS_SOURCE_GHG' }

			if value not in allowed:
				raise ValueError( 'Unsupported Envirofacts table. Use TRI_FACILITY, TRI_RELEASE, '
				                  'or EF_W_EMISSIONS_SOURCE_GHG.' )

			return value

		except Exception as e:
			raise

	def validate_state_code( state_code: str='' ) -> str:
		"""Validate an optional state code.

		Purpose:
		    Trim and uppercase the supplied code; allow blank or exactly two alphabetic characters.

		Args:
		    state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
		        to an empty string.

		Returns:
		    str: Normalized two-letter code or an empty string.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			value = ( state_code or '' ).strip( ).upper( )

			if not value:
				return ''

			if not re.fullmatch( r'[A-Z]{2}', value ):
				raise ValueError( 'state_code must be blank or a two-letter code.' )

			return value

		except Exception as e:
			raise

	def validate_limit( limit: int ) -> int:
		"""Validate the record limit.

		Purpose:
		    Require an integer from 1 through 500, excluding booleans.

		Args:
		    limit (int): Integer record limit from 1 through 500; booleans are rejected.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:


			throw_if( 'limit', limit )

			if type( limit ) is not int or limit < 1 or limit > 500:
				raise ValueError( 'limit must be between 1 and 500.' )

			return limit

		except Exception as e:
			raise

	def request( url: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an Envirofacts request.

		Purpose:
		    Trim the URL, validate the timeout, issue a GET without query-string parameters, and
		    require a JSON list of dictionaries.

		Args:
		    url (str): Nonblank request URL, trimmed before retrieval.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Endpoint URL, request parameters, and raw decoded response.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )


			state.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time


			state.response = requests.get( url=state.url, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, list ) or any( not isinstance( row, dict ) for row in state.payload ):
				raise ValueError( 'Envirofacts returned an invalid table response.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def shape_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape provider records for display.

		Purpose:
		    Skip non-dictionary records and replace underscores in field names with spaces before
		    applying title case; preserve associated values unless transformed keys collide.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented row dictionaries.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				if not isinstance( item, dict ):
					continue

				row: Dict[ str, Any ] = { }

				for key, value in item.items( ):
					friendly_key = str( key ).replace( '_', ' ' ).title( )
					row[ friendly_key ] = value

				rows.append( row )

			return rows

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped table records.

		Purpose:
		    Combine table name, mode, retained request metadata, summary, shaped rows, and raw
		    response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, table name, URL, descriptive parameters, summary, shaped rows, and
		        raw record list.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'table_name': state.table_name, 'url': state.url,
					'params': state.params, 'summary': summarize_rows( rows ), 'rows': rows,
					'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped table records.

		Purpose:
		    Count rows and extract the first row's facility and state using alternative display
		    field names.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_facility, and first_state.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_facility = ''
			first_state = ''

			if rows:
				first_facility = str(
					rows[ 0 ].get( 'Facility Name', '' ) or rows[ 0 ].get( 'Primary Name', '' ) or
					rows[ 0 ].get( 'Name', '' ) or '' )

				first_state = str(
					rows[ 0 ].get( 'State', '' ) or rows[ 0 ].get( 'State Abbr', '' ) or rows[
						0 ].get( 'St', '' ) or '' )

			return { 'count': count, 'first_facility': first_facility, 'first_state': first_state }

		except Exception as e:
			raise

	try:
		throw_if( 'table_name', table_name )
		throw_if( 'limit', limit )
		throw_if( 'time', time )

		state.mode = 'table'
		state.path = resolve_table_path( table_name=table_name, state_code=state_code,
			facility_name=facility_name, limit=limit )
		state.params = { 'table_name': state.table_name, 'state_code': state.state_code,
				'facility_name': state.facility_name, 'limit': state.limit }

		request( url=f'{state.base_url}/{state.path}', time=time )

		records = state.payload if isinstance( state.payload, list ) else [ ]
		rows = shape_rows( records )

		return package_response( rows )

	except Exception as e:
		raise
