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

class EnviroFacts( Fetcher ):
	"""EPA Envirofacts table retrieval adapter.

	Purpose:
	    Retrieve supported EPA table records through path-based Envirofacts queries, apply
	    optional state and facility filters, and package display-oriented records.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    mode (Optional[str]): Selected retrieval operation.
	    table_name (Optional[str]): Selected normalized Envirofacts table identifier.
	    state_code (Optional[str]): Optional normalized two-letter state filter.
	    facility_name (Optional[str]): Optional facility-name filter.
	    limit (Optional[int]): Requested record limit.
	    path (Optional[str]): Encoded relative table query path.
	    params (Optional[Dict[str, Any]]): Descriptive table filters retained for output; not
	        sent as query-string parameters.
	    payload (Optional[Any]): Latest decoded list of table records.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	mode: Optional[ str ]
	table_name: Optional[ str ]
	state_code: Optional[ str ]
	facility_name: Optional[ str ]
	limit: Optional[ int ]
	path: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the Envirofacts base URL, TRI_FACILITY table, default limit of 25, JSON
		    headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://data.epa.gov/efservice'
		self.mode = 'table'
		self.table_name = 'TRI_FACILITY'
		self.state_code = ''
		self.facility_name = ''
		self.limit = 25
		self.path = ''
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
		return [ 'base_url', 'mode', 'table_name', 'state_code', 'facility_name', 'limit', 'path',
				'params', 'payload', 'result', 'response', 'url', 'timeout', 'agents', 'headers',
				'validate_table_name', 'validate_state_code', 'validate_limit',
				'resolve_table_path', 'shape_rows', 'summarize_rows', 'package_response',
				'request',
				'fetch_table', 'fetch', 'create_schema' ]
	
	def validate_table_name( self, table_name: str ) -> str:
		"""Validate an Envirofacts table name.

		Purpose:
		    Trim and uppercase the name and require one of the supported tables.

		Args:
		    table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
		        uppercased.

		Returns:
		    str: Normalized accepted table name.

		Raises:
		    Error: Raised when the supplied value fails validation.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = 'validate_table_name( self, table_name: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_state_code( self, state_code: str='' ) -> str:
		"""Validate an optional state code.

		Purpose:
		    Trim and uppercase the supplied code; allow blank or exactly two alphabetic characters.

		Args:
		    state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
		        to an empty string.

		Returns:
		    str: Normalized two-letter code or an empty string.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			value = ( state_code or '' ).strip( ).upper( )
			
			if not value:
				return ''
			
			if not re.fullmatch( r'[A-Z]{2}', value ):
				raise ValueError( 'state_code must be blank or a two-letter code.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = "validate_state_code( self, state_code: str='' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the record limit.

		Purpose:
		    Require an integer from 1 through 500, excluding booleans.

		Args:
		    limit (int): Integer record limit from 1 through 500; booleans are rejected.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			

			throw_if( 'limit', limit )

			if type( limit ) is not int or limit < 1 or limit > 500:
				raise ValueError( 'limit must be between 1 and 500.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def resolve_table_path( self, table_name: str, state_code: str='',
			facility_name: str='', limit: int=25 ) -> str:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.table_name = self.validate_table_name( table_name )
			self.state_code = self.validate_state_code( state_code )
			self.facility_name = ( facility_name or '' ).strip( )
			self.limit = self.validate_limit( limit )
			
			segments: List[ str ] = [ self.table_name ]
			
			if self.state_code:
				if self.table_name == 'EF_W_EMISSIONS_SOURCE_GHG':
					segments.extend( [ 'STATE', self.state_code ] )
				else:
					segments.extend( [ 'STATE_ABBR', self.state_code ] )
			
			if self.facility_name:
				if self.table_name == 'EF_W_EMISSIONS_SOURCE_GHG':
					segments.extend( [ 'FACILITY_NAME', self.facility_name ] )
				else:
					segments.extend( [ 'FACILITY_NAME', self.facility_name ] )
			
			segments.extend( [ 'ROWS', f'0:{self.limit - 1}', 'JSON' ] )
			
			self.path = '/'.join( [ urllib.parse.quote( str( segment ), safe='' ) for segment in
					segments ] )
			
			return self.path
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = "resolve_table_path( self, table_name: str, state_code: str='', facility_name: str='', limit: int=25 ) -> str"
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
			exception.cause = 'EnviroFacts'
			exception.method = 'shape_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped table records.

		Purpose:
		    Count rows and extract the first row's facility and state using alternative display
		    field names.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_facility, and first_state.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'table_name': self.table_name, 'url': self.url,
					'params': self.params, 'summary': self.summarize_rows( rows ), 'rows': rows,
					'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, url: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )

			
			self.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			
			
			self.response = requests.get( url=self.url, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, list ) or any( not isinstance( row, dict ) for row in self.payload ):
				raise ValueError( 'Envirofacts returned an invalid table response.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = 'request( self, url: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_table( self, table_name: str, state_code: str='', facility_name: str='',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'table_name', table_name )
			throw_if( 'limit', limit )
			throw_if( 'time', time )
			
			self.mode = 'table'
			self.path = self.resolve_table_path( table_name=table_name, state_code=state_code,
				facility_name=facility_name, limit=limit )
			self.params = { 'table_name': self.table_name, 'state_code': self.state_code,
					'facility_name': self.facility_name, 'limit': self.limit }
			
			self.request( url=f'{self.base_url}/{self.path}', time=time )
			
			records = self.payload if isinstance( self.payload, list ) else [ ]
			rows = self.shape_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = "fetch_table( self, table_name: str, state_code: str='', facility_name: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, table_name: str='TRI_FACILITY', state_code: str='', facility_name: str='',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve Envirofacts records using the public entry point.

		Purpose:
		    Delegate to fetch_table with the selected table and optional filters.

		Args:
		    table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
		        uppercased. Defaults to 'TRI_FACILITY'.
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			return self.fetch_table( table_name=table_name, state_code=state_code,
				facility_name=facility_name, limit=limit, time=time )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EnviroFacts'
			exception.method = "fetch( self, table_name: str='TRI_FACILITY', state_code: str='', facility_name: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'EnviroFacts'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
