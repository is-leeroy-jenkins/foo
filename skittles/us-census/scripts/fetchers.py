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

class CensusData( Fetcher ):
	"""U.S. Census Bureau dataset API adapter.

	Purpose:
	    Retrieve dataset variable metadata and geographic data tables, applying variable
	    selection and optional predicates and converting tabular JSON to column names and row
	    dictionaries.

	Attributes:
	    api_key (Optional[str]): Census API key loaded from configuration; attached to data
	        requests when present.
	    base_url (Optional[str]): Base provider API URL.
	    year (Optional[str]): Requested four-digit Census vintage.
	    dataset (Optional[str]): Requested dataset path.
	    mode (Optional[str]): Selected retrieval operation.
	    fields (Optional[List[str]]): Parsed list of requested variable names.
	    geography_for (Optional[str]): Required target geography selector for data retrieval.
	    geography_in (Optional[str]): Optional parent geography selector.
	    predicates (Optional[Dict[str, Any]]): Parsed additional query predicates.
	    params (Optional[Dict[str, Any]]): Latest query parameters, including the key when
	        configured.
	    payload (Optional[Any]): Latest decoded metadata object or tabular data array.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest endpoint URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	year: Optional[ str ]
	dataset: Optional[ str ]
	mode: Optional[ str ]
	fields: Optional[ List[ str ] ]
	geography_for: Optional[ str ]
	geography_in: Optional[ str ]
	predicates: Optional[ Dict[ str, Any ] ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured Census API key, configure the base data URL, JSON headers,
		    twenty-second timeout, and empty dataset, geography, and response state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.CENSUS_API_KEY
		self.base_url = 'https://api.census.gov/data'
		self.year = None
		self.dataset = None
		self.mode = None
		self.fields = [ ]
		self.geography_for = None
		self.geography_in = None
		self.predicates = { }
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents, }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'year', 'dataset', 'mode', 'fields', 'geography_for',
				'geography_in', 'predicates', 'params', 'payload', 'result', 'response', 'url',
				'timeout', 'agents', 'headers', 'normalize_fields', 'parse_predicates',
				'shape_table', 'fetch_variables', 'fetch_data', 'fetch', 'create_schema' ]
	
	def normalize_fields( self, fields: str ) -> str:
		"""Parse Census variable selection.

		Purpose:
		    Split comma-separated names, trim and discard blank entries, retain the resulting list,
		    and reject an empty selection.

		Args:
		    fields (str): Nonblank comma-separated Census variable names.

		Returns:
		    str: Comma-separated nonblank variable names.

		Raises:
		    Error: Raised when field selection is missing or cannot produce any variables.
		"""
		try:
			throw_if( 'fields', fields )
			
			self.fields = [ field.strip( ) for field in fields.split( ',' ) if
					field and field.strip( ) ]
			
			if not self.fields:
				raise ValueError( 'At least one Census field is required.' )
			
			return ','.join( self.fields )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = 'normalize_fields( self, fields: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def parse_predicates( self, predicates: str='' ) -> Dict[ str, Any ]:
		"""Parse additional Census predicates.

		Purpose:
		    Reset the predicate dictionary, parse nonblank lines on the first equals sign, trim
		    names and values, and reject missing separators or blank keys and values.

		Args:
		    predicates (str): Optional newline-separated key=value filters. Defaults to an empty
		        string.

		Returns:
		    Dict[str, Any]: Parsed predicate names mapped to string values; duplicate names retain
		        the last value.

		Raises:
		    Error: Raised when a predicate line is malformed.
		"""
		try:
			self.predicates = { }
			text = ( predicates or '' ).strip( )
			
			if not text:
				return self.predicates
			
			for line in text.splitlines( ):
				clean = str( line or '' ).strip( )
				
				if not clean:
					continue
				
				if '=' not in clean:
					raise ValueError( 'Each Census predicate line must use key=value format.' )
				
				key, value = clean.split( '=', 1 )
				key = key.strip( )
				value = value.strip( )
				
				throw_if( 'predicate key', key )
				throw_if( 'predicate value', value )
				
				self.predicates[ key ] = value
			
			return self.predicates
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = "parse_predicates( self, predicates: str='' ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception
	
	def shape_table( self, rows: List[ Any ] ) -> Dict[ str, Any ]:
		"""Convert Census table rows to records.

		Purpose:
		    Use the first list row as column names, convert subsequent list rows to dictionaries,
		    fill missing cells with empty strings, and ignore extra cells and non-list data rows.

		Args:
		    rows (List[Any]): Census tabular response containing a header row followed by records.

		Returns:
		    Dict[str, Any]: Column names, row dictionaries, and record count; empty collections for
		        empty input.

		Raises:
		    Error: Raised when table shaping fails.
		"""
		try:
			if not rows:
				return { 'columns': [ ], 'rows': [ ], 'count': 0, }
			
			headers = rows[ 0 ] if isinstance( rows[ 0 ], list ) else [ ]
			data_rows = rows[ 1: ] if len( rows ) > 1 else [ ]
			records: List[ Dict[ str, Any ] ] = [ ]
			
			for row in data_rows:
				if isinstance( row, list ) and headers:
					records.append( { headers[ index ]: row[ index ] if index < len( row ) else ''
							for index in range( len( headers ) ) } )
			
			return { 'columns': headers, 'rows': records, 'count': len( records ), }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = 'shape_table( self, rows: List[ Any ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_variables( self, year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve Census variable metadata.

		Purpose:
		    Validate vintage and dataset path, request variables.json without an API key, and reject
		    non-object or error-bearing JSON.

		Args:
		    year (str): Four-digit Census dataset vintage.
		    dataset (str): Dataset path containing slash-separated segments of letters, digits,
		        underscores, or hyphens.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters excluding the key, and decoded variable metadata.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'year', year )
			throw_if( 'dataset', dataset )

			self.mode = 'variables'
			self.year = year
			self.dataset = dataset
			throw_if( 'time', time )
			self.timeout = time
			if not re.fullmatch( r'\d{4}', self.year ):
				raise ValueError( 'year must be a four-digit Census vintage.' )
			if not re.fullmatch( r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*', self.dataset ):
				raise ValueError( 'dataset must contain valid Census dataset path segments.' )
			self.url = f'{self.base_url}/{self.year}/{self.dataset}/variables.json'
			self.params = { }
			
			# Census metadata does not require an API key.
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ) or self.payload.get( 'error' ):
				raise ValueError( 'Census variables response must be a valid JSON object.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'key' },
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = 'fetch_variables( self, year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_data( self, year: str, dataset: str, fields: str, geography_for: str='',
			geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve Census geographic data.

		Purpose:
		    Validate dataset identifiers, parse predicates and variables, require target geography,
		    and attach optional parent geography and configured API key. Require a JSON table with a
		    list header row and shape its records.

		Args:
		    year (str): Four-digit Census dataset vintage.
		    dataset (str): Dataset path containing slash-separated segments of letters, digits,
		        underscores, or hyphens.
		    fields (str): Nonblank comma-separated Census variable names.
		    geography_for (str): Required Census geography selector for the 'for' parameter.
		    geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
		        to an empty string.
		    predicates (str): Optional newline-separated key=value filters. Defaults to an empty
		        string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters excluding the key, shaped columns and records, and
		        raw tabular response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'year', year )
			throw_if( 'dataset', dataset )
			throw_if( 'fields', fields )
			throw_if( 'geography_for', geography_for )

			
			self.mode = 'data'
			self.year = year
			self.dataset = dataset
			self.geography_for = geography_for
			self.geography_in = geography_in
			self.predicates = self.parse_predicates( predicates )
			throw_if( 'time', time )
			self.timeout = time
			if not re.fullmatch( r'\d{4}', self.year ):
				raise ValueError( 'year must be a four-digit Census vintage.' )
			if not re.fullmatch( r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*', self.dataset ):
				raise ValueError( 'dataset must contain valid Census dataset path segments.' )
			self.url = f'{self.base_url}/{self.year}/{self.dataset}'
			self.params = { 'get': self.normalize_fields( fields ), 'for': self.geography_for, }
			
			if self.geography_in:
				self.params[ 'in' ] = self.geography_in
			
			if self.predicates:
				self.params.update( self.predicates )
			
			if self.api_key:
				self.params[ 'key' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, list ) or not self.payload or not isinstance( self.payload[ 0 ], list ):
				raise ValueError( 'Census data response must be a table with a header row.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'key' },
					'data': self.shape_table( self.payload ), 'raw': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = "fetch_data( self, year: str, dataset: str, fields: str, geography_for: str='', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='variables', year: str='2022', dataset: str='acs/acs5',
			fields: str='NAME,B01001_001E', geography_for: str='state:*', geography_in: str='',
			predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a Census retrieval operation.

		Purpose:
		    Select variables metadata or geographic data retrieval and forward the applicable
		    arguments.

		Args:
		    mode (str): variables or data. Defaults to 'variables'.
		    year (str): Four-digit Census dataset vintage. Defaults to '2022'.
		    dataset (str): Dataset path containing slash-separated segments of letters, digits,
		        underscores, or hyphens. Defaults to 'acs/acs5'.
		    fields (str): Nonblank comma-separated Census variable names. Defaults to
		        'NAME,B01001_001E'.
		    geography_for (str): Required Census geography selector for the 'for' parameter.
		        Defaults to 'state:*'.
		    geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
		        to an empty string.
		    predicates (str): Optional newline-separated key=value filters. Defaults to an empty
		        string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Packaged variable metadata or shaped geographic data response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'variables':
				return self.fetch_variables( year=year, dataset=dataset, time=time )
			
			if self.mode == 'data':
				return self.fetch_data( year=year, dataset=dataset, fields=fields,
					geography_for=geography_for, geography_in=geography_in, predicates=predicates,
					time=time )
			
			raise ValueError( "Unsupported Census mode. Use 'variables' or 'data'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = "fetch( self, mode: str='variables', year: str='2022', dataset: str='acs/acs5', fields: str='NAME,B01001_001E', geography_for: str='state:*', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible function description with object parameter definitions and
		    required argument names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Nonempty parameter-property definitions.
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
			
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': (f"{description.strip( )} This function uses the "
					                f"{tool.strip( )} service."),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'CensusData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
