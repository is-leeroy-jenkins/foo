'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetchers.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="fetchers.py" company="Terry D. Eppler">

	     fetchers.py
	     Copyright ©  2022  Terry Eppler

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
    fetchers.py
  </summary>
  ******************************************************************************************
'''
from __future__ import annotations

import math
import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response


if __package__:
	from . import config as cfg
	from .boogr import Error, Logger
	from .core import Result
else:
	import config as cfg
	from boogr import Error, Logger
	from core import Result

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

class Fetcher:
	"""Shared retrieval contract and request state.

	Purpose:
	    Defines the common instance state for Foo retrieval adapters. Subclasses implement the fetch operation and determine the concrete result format.

	Attributes:
	    timeout (Optional[int]): Request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest resource URL.
	    result (Optional[Result]): Base retrieval result; concrete adapters may use other formats.
	    query (Optional[str]): Latest search or provider query.
	"""
	timeout: Optional[ int ]
	headers: Optional[ Dict[ str, Any ] ]
	response: Optional[ Response ]
	url: Optional[ str ]
	result: Optional[ Result ]
	query: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize shared retrieval state.

		Purpose:
		    Set timeout, headers, response, URL, result, and query to None without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		self.timeout = None
		self.headers = None
		self.response = None
		self.url = None
		self.result = None
		self.query = None
	
	def __dir__( self ) -> list[ str ]:
		"""Return exposed base member names.

		Purpose:
		    Provide the explicit member list used by dir() for the base retrieval adapter.

		Returns:
		    list[str]: Timeout, headers, response, URL, result, query, and fetch member names.
		"""
		return [ 'timeout', 'headers', 'response', 'url', 'result', 'query', 'fetch' ]
	
	def fetch( self, query: str, url: str, time: int=10 ) -> Result | None:
		"""Define the subclass retrieval contract.

		Purpose:
		    Provide the base method signature for retrieval adapters. This implementation always raises NotImplementedError and issues no request.

		Args:
		    query (str): Search text or provider query.
		    url (str): Target resource URL.
		    time (int): Requested timeout in seconds. Defaults to 10.

		Returns:
		    Result | None: Declared subclass result contract; the base method never returns.

		Raises:
		    NotImplementedError: Always raised because subclasses must implement retrieval.
		"""
		raise NotImplementedError( 'Must be implemented by a subclass.' )

class UvIndex( Fetcher ):
	"""EPA daily and hourly UV Index forecast adapter.

	Purpose:
	    Retrieve EPA UV Index forecasts by ZIP code or city and state using encoded location
	    paths, shape records and summarize the maximum finite UV value.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    mode (Optional[str]): Selected retrieval operation.
	    zip_code (Optional[str]): Latest normalized ZIP or ZIP+4 selection.
	    city (Optional[str]): Latest trimmed city selection.
	    state (Optional[str]): Latest normalized two-letter state selection.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    params (Optional[Dict[str, Any]]): Descriptive location parameters retained for output;
	        not sent as query-string parameters.
	    payload (Optional[Any]): Latest decoded forecast record list.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	mode: Optional[ str ]
	zip_code: Optional[ str ]
	city: Optional[ str ]
	state: Optional[ str ]
	endpoint: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure EPA dmapservice base URL, daily-zip mode, empty location and response state,
		    JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://data.epa.gov/dmapservice'
		self.mode = 'daily-zip'
		self.zip_code = ''
		self.city = ''
		self.state = ''
		self.endpoint = ''
		self.params = { }
		self.payload = [ ]
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'mode', 'zip_code', 'city', 'state', 'endpoint', 'params', 'payload',
				'result', 'response', 'url', 'timeout', 'agents', 'headers', 'validate_mode',
				'validate_zip_code', 'validate_city', 'validate_state', 'shape_rows',
				'summarize_rows', 'package_response', 'request', 'fetch_daily_zip',
				'fetch_daily_city_state', 'fetch_hourly_zip', 'fetch_hourly_city_state', 'fetch',
				'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate a UV Index retrieval mode.

		Purpose:
		    Trim and lowercase the mode and reject unsupported operations.

		Args:
		    mode (str): daily-zip, daily-city-state, hourly-zip, or hourly-city-state; trimmed and
		        lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			value = mode.strip( ).lower( )
			allowed = { 'daily-zip', 'daily-city-state', 'hourly-zip', 'hourly-city-state' }
			if value not in allowed:
				raise ValueError( "Unsupported EPA UV Index mode. Use 'daily-zip', "
				                  "'daily-city-state', 'hourly-zip', or 'hourly-city-state'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_zip_code( self, zip_code: str ) -> str:
		"""Validate ZIP or ZIP+4 format.

		Purpose:
		    Trim the value and require five digits with an optional hyphen and four additional
		    digits.

		Args:
		    zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.

		Returns:
		    str: Trimmed accepted ZIP code.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'zip_code', zip_code )
			
			value = zip_code.strip( )
			
			if not re.fullmatch( r'\d{5}(?:-\d{4})?', value ):
				raise ValueError( 'zip_code must be a valid 5-digit ZIP or ZIP+4 value.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'validate_zip_code( self, zip_code: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_city( self, city: str ) -> str:
		"""Validate a city path value.

		Purpose:
		    Trim the city and reject empty values or path separators.

		Args:
		    city (str): Nonblank city name without forward or backward path separators.

		Returns:
		    str: Trimmed city name.

		Raises:
		    Error: Raised when the supplied value fails validation.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'validate_city( self, city: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_state( self, state: str ) -> str:
		"""Validate a state code.

		Purpose:
		    Trim and uppercase the code and require exactly two letters.

		Args:
		    state (str): Two-letter alphabetic state code after trimming and uppercasing.

		Returns:
		    str: Normalized two-letter code.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'state', state )
			
			value = state.strip( ).upper( )
			
			if not re.fullmatch( r'[A-Z]{2}', value ):
				raise ValueError( 'state must be a two-letter abbreviation.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'validate_state( self, state: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def shape_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape provider records for display.

		Purpose:
		    Skip non-dictionary records and replace underscores in field names with spaces before
		    applying title case; preserve associated values unless transformed keys collide.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented row dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'shape_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize UV forecast rows.

		Purpose:
		    Count rows, retain the first nonempty location and alert, and find the maximum finite
		    convertible UV value using supported alternate field names.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_uv, first_location, and first_alert.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, url: str, params: Dict[ str, Any ],
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )
			throw_if( 'params', params )

			
			self.url = url.strip( )
			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			self.params = params
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			
			
			self.response = requests.get( url=self.url, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, list ) or any( not isinstance( item, dict ) for item in self.payload ):
				raise ValueError( 'EPA returned an invalid UV Index forecast response.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'request( self, url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_daily_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve daily UV forecasts by ZIP code.

		Purpose:
		    Validate the location, encode its values as URL path segments, request the EPA daily
		    endpoint, and shape and summarize the returned records.

		Args:
		    zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'zip_code', zip_code )

			
			self.mode = 'daily-zip'
			self.zip_code = self.validate_zip_code( zip_code )
			self.endpoint = 'getEnvirofactsUVDAILY'
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'zip_code': self.zip_code }
			self.url = (f'{self.base_url}/{self.endpoint}/ZIP/'
			            f'{urllib.parse.quote( self.zip_code, safe="" )}/JSON')
			
			self.request( url=self.url, params=self.params, time=self.timeout )
			
			records = self.payload if isinstance( self.payload, list ) else [ ]
			rows = self.shape_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'fetch_daily_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_daily_city_state( self, city: str, state: str,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve daily UV forecasts by city and state.

		Purpose:
		    Validate the location, encode its values as URL path segments, request the EPA daily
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'city', city )
			throw_if( 'state', state )

			
			self.mode = 'daily-city-state'
			self.city = self.validate_city( city )
			self.state = self.validate_state( state )
			self.endpoint = 'getEnvirofactsUVDAILY'
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'city': self.city, 'state': self.state }
			self.url = (f'{self.base_url}/{self.endpoint}/CITY/'
			            f'{urllib.parse.quote( self.city, safe="" )}/STATE/'
			            f'{urllib.parse.quote( self.state, safe="" )}/JSON')
			
			self.request( url=self.url, params=self.params, time=self.timeout )
			
			records = self.payload if isinstance( self.payload, list ) else [ ]
			rows = self.shape_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'fetch_daily_city_state( self, city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_hourly_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve hourly UV forecasts by ZIP code.

		Purpose:
		    Validate the location, encode its values as URL path segments, request the EPA hourly
		    endpoint, and shape and summarize the returned records.

		Args:
		    zip_code (str): Five-digit ZIP or ZIP+4 string after trimming.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'zip_code', zip_code )

			
			self.mode = 'hourly-zip'
			self.zip_code = self.validate_zip_code( zip_code )
			self.endpoint = 'getEnvirofactsUVHOURLY'
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'zip_code': self.zip_code }
			self.url = (f'{self.base_url}/{self.endpoint}/ZIP/'
			            f'{urllib.parse.quote( self.zip_code, safe="" )}/JSON')
			
			self.request( url=self.url, params=self.params, time=self.timeout )
			
			records = self.payload if isinstance( self.payload, list ) else [ ]
			rows = self.shape_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'fetch_hourly_zip( self, zip_code: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_hourly_city_state( self, city: str, state: str,
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'city', city )
			throw_if( 'state', state )

			
			self.mode = 'hourly-city-state'
			self.city = self.validate_city( city )
			self.state = self.validate_state( state )
			self.endpoint = 'getEnvirofactsUVHOURLY'
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'city': self.city, 'state': self.state }
			self.url = (f'{self.base_url}/{self.endpoint}/CITY/'
			            f'{urllib.parse.quote( self.city, safe="" )}/STATE/'
			            f'{urllib.parse.quote( self.state, safe="" )}/JSON')
			
			self.request( url=self.url, params=self.params, time=self.timeout )
			
			records = self.payload if isinstance( self.payload, list ) else [ ]
			rows = self.shape_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'fetch_hourly_city_state( self, city: str, state: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='daily-zip', zip_code: str='', city: str='', state: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an EPA UV Index retrieval operation.

		Purpose:
		    Validate mode and select daily or hourly retrieval by ZIP or city/state.

		Args:
		    mode (str): daily-zip, daily-city-state, hourly-zip, or hourly-city-state; trimmed and
		        lowercased. Defaults to 'daily-zip'.
		    zip_code (str): Five-digit ZIP or ZIP+4 string after trimming. Defaults to an empty
		        string; required in ZIP modes.
		    city (str): Nonblank city name without forward or backward path separators. Defaults to
		        an empty string; required in city/state modes.
		    state (str): Two-letter alphabetic state code after trimming and uppercasing. Defaults
		        to an empty string; required in city/state modes.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = self.validate_mode( mode )
			
			if self.mode == 'daily-zip':
				return self.fetch_daily_zip( zip_code=zip_code, time=time )
			
			if self.mode == 'daily-city-state':
				return self.fetch_daily_city_state( city=city, state=state, time=time )
			
			if self.mode == 'hourly-zip':
				return self.fetch_hourly_zip( zip_code=zip_code, time=time )
			
			if self.mode == 'hourly-city-state':
				return self.fetch_hourly_city_state( city=city, state=state, time=time )
			
			raise ValueError( "Unsupported mode. Use 'daily-zip', 'daily-city-state', "
			                  "'hourly-zip', or 'hourly-city-state'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = "fetch( self, mode: str='daily-zip', zip_code: str='', city: str='', state: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible function description with object parameter properties and
		    required argument names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Nonempty parameter-property dictionary.
		    required (list[str] | None): Required argument names; None selects all property names.

		Returns:
		    Dict[str, Any]: Function name, service-qualified description, and nested parameter
		        schema.

		Raises:
		    Error: Raised when validation or schema construction fails.
		"""
		try:
			throw_if( 'function', function )
			throw_if( 'tool', tool )
			throw_if( 'description', description )
			throw_if( 'parameters', parameters )
			
			if not isinstance( parameters, dict ):
				raise ValueError( 'parameters must be a dict of param_name -> schema definition.' )
			
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': (f'{description.strip( )} This function uses the '
					                f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required, } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'UvIndex'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
