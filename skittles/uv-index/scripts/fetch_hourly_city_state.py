"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_hourly_city_state.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_hourly_city_state.py' company='Terry D. Eppler'>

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
    fetch_hourly_city_state.py — UvIndex skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import math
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

def fetch_hourly_city_state( city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve hourly UV forecasts by city and state.

	Purpose:
	    Validate the location, encode its values as URL path segments, request the EPA hourly
	    endpoint, and shape and summarize the returned records.

	Args:
	    city (str): Nonblank city name without forward or backward path separators.
	    state (str): Two-letter alphabetic state code after trimming and uppercasing.
	    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
	        20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
	        provider data.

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
	state.base_url = 'https://data.epa.gov/dmapservice'
	state.mode = 'daily-zip'
	state.zip_code = ''
	state.city = ''
	state.state = ''
	state.endpoint = ''
	state.params = { }
	state.payload = [ ]
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def validate_city( city: str ) -> str:
		"""Validate a city path value.

		Purpose:
		    Trim the city and reject empty values or path separators.

		Args:
		    city (str): Nonblank city name without forward or backward path separators.

		Returns:
		    str: Trimmed city name.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'city', city )

			value = city.strip( )

			if not value:
				raise ValueError( 'city cannot be empty.' )

			if '/' in value or '\\' in value:
				raise ValueError( 'city cannot contain path separators.' )

			return value

		except Exception as e:
			raise

	def validate_state( state: str ) -> str:
		"""Validate a state code.

		Purpose:
		    Trim and uppercase the code and require exactly two letters.

		Args:
		    state (str): Two-letter alphabetic state code after trimming and uppercasing.

		Returns:
		    str: Normalized two-letter code.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'state', state )

			value = state.strip( ).upper( )

			if not re.fullmatch( r'[A-Z]{2}', value ):
				raise ValueError( 'state must be a two-letter abbreviation.' )

			return value

		except Exception as e:
			raise

	def request( url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an EPA UV Index request.

		Purpose:
		    Validate URL, parameter dictionary and timeout; retain descriptive parameters but issue
		    a GET using only the URL and headers, and require a JSON list of dictionaries.

		Args:
		    url (str): Nonblank request URL, trimmed before retrieval.
		    params (Dict[str, Any]): Descriptive request parameter dictionary.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Endpoint URL, request parameters, and raw decoded response.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )
			throw_if( 'params', params )


			state.url = url.strip( )
			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			state.params = params
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time


			state.response = requests.get( url=state.url, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, list ) or any( not isinstance( item, dict ) for item in state.payload ):
				raise ValueError( 'EPA returned an invalid UV Index forecast response.' )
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
		"""Package shaped provider records.

		Purpose:
		    Combine retained operation and request metadata with row summary statistics, shaped
		    rows, and raw response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize UV forecast rows.

		Purpose:
		    Count rows, retain the first nonempty location and alert, and find the maximum finite
		    convertible UV value using supported alternate field names.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_uv, first_location, and first_alert.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			max_uv = None
			first_location = ''
			first_alert = ''

			for row in rows or [ ]:
				if not first_location:
					first_location = str( row.get( 'City', '' ) or row.get( 'Zip', '' ) or
					                      row.get( 'State', '' ) or '' )

				if not first_alert:
					first_alert = str( row.get( 'Uv Alert', '' ) or row.get( 'Alert', '' ) or '' )

				uv_value = row.get( 'Uv Value' )
				if uv_value is None:
					uv_value = row.get( 'Index' )
				if uv_value is None:
					uv_value = row.get( 'Uv Index' )

				try:
					if uv_value is not None and str( uv_value ).strip( ):
						value = float( uv_value )
						if math.isfinite( value ) and (max_uv is None or value > max_uv):
							max_uv = value
				except Exception:
					pass

			return { 'count': count, 'max_uv': max_uv, 'first_location': first_location,
					'first_alert': first_alert }

		except Exception as e:
			raise

	try:
		throw_if( 'city', city )
		throw_if( 'state', state )


		state.mode = 'hourly-city-state'
		state.city = validate_city( city )
		state.state = validate_state( state )
		state.endpoint = 'getEnvirofactsUVHOURLY'
		throw_if( 'time', time )
		state.timeout = time
		state.params = { 'city': state.city, 'state': state.state }
		state.url = (f'{state.base_url}/{state.endpoint}/CITY/'
		            f'{urllib.parse.quote( state.city, safe="" )}/STATE/'
		            f'{urllib.parse.quote( state.state, safe="" )}/JSON')

		request( url=state.url, params=state.params, time=state.timeout )

		records = state.payload if isinstance( state.payload, list ) else [ ]
		rows = shape_rows( records )

		return package_response( rows )

	except Exception as e:
		raise
