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

class GlobalHealthData( Fetcher ):
	"""WHO Global Health Observatory retrieval adapter.

	Purpose:
	    Retrieve the WHO indicator metadata registry page or query the configured GHO API
	    endpoint, decoding JSON responses and retaining non-JSON content as HTML or text.

	Attributes:
	    api_key (Optional[str]): WHO API key loaded from configuration; sent in X-API-Key when
	        present.
	    base_url (Optional[str]): WHO Global Health Observatory website base URL.
	    athena_base_url (Optional[str]): Configured GHO API base URL used by athena mode.
	    mode (Optional[str]): Selected retrieval operation.
	    query_path (Optional[str]): Normalized relative GHO API query path.
	    fmt (Optional[str]): Requested provider output format.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded JSON response or HTML/text dictionary.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest endpoint URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	athena_base_url: Optional[ str ]
	mode: Optional[ str ]
	query_path: Optional[ str ]
	fmt: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured WHO API key, initialize the registry and GHO API base URLs, JSON
		    headers, twenty-second timeout, registry mode, and JSON format default.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.WHO_API_KEY
		self.base_url = 'https://www.who.int/data/gho'
		self.athena_base_url = 'https://ghoapi.azureedge.net/api'
		self.mode = 'indicator_registry'
		self.query_path = ''
		self.fmt = 'json'
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents, }
		
		if self.api_key:
			self.headers[ 'X-API-Key' ] = self.api_key
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'athena_base_url', 'mode', 'query_path', 'fmt', 'params',
				'payload', 'result', 'response', 'url', 'timeout', 'agents', 'headers',
				'normalize_query_path', 'fetch_indicator_registry', 'fetch_athena', 'fetch',
				'create_schema' ]
	
	def normalize_query_path( self, query_path: str ) -> str:
		"""Normalize a relative GHO query path.

		Purpose:
		    Trim whitespace and leading slashes, then reject empty paths, full HTTP or HTTPS URLs,
		    and any parent-directory markers.

		Args:
		    query_path (str): Nonblank relative query path; leading slashes and surrounding
		        whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
		        rejected.

		Returns:
		    str: Accepted normalized relative query path.

		Raises:
		    Error: Raised when the path is missing or fails the path checks.
		"""
		try:
			throw_if( 'query_path', query_path )
			
			value = query_path.strip( ).lstrip( '/' )
			
			if not value:
				raise ValueError( "Argument 'query_path' cannot be empty!" )
			
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'query_path must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'query_path cannot contain parent-directory markers.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalHealthData'
			exception.method = 'normalize_query_path( self, query_path: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def fetch_indicator_registry( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve the WHO indicator metadata registry.

		Purpose:
		    Request the registry webpage with the configured key header when present. Decode JSON
		    when the content type includes application/json; otherwise retain response text under
		    html.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, empty parameters, and decoded JSON or an HTML
		        dictionary.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'indicator_registry'
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/indicator-metadata-registry'
			self.params = { }
			
			
			if self.api_key:
				self.headers[ 'X-API-Key' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = { 'html': self.response.text, }
			
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalHealthData'
			exception.method = 'fetch_indicator_registry( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_athena( self, query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve GHO API data using a relative path.

		Purpose:
		    Normalize the query path, attach the requested $format parameter and configured key
		    header when present, and issue a GET request. Decode JSON for application/json
		    responses; otherwise retain response text.

		Args:
		    query_path (str): Nonblank relative query path; leading slashes and surrounding
		        whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
		        rejected.
		    fmt (str): Nonblank provider output format passed as $format. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or a text
		        dictionary.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'athena'
			self.query_path = self.normalize_query_path( query_path )
			throw_if( 'fmt', fmt )
			self.fmt = fmt
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.athena_base_url}/{self.query_path}'
			self.params = { }
			
			
			if self.fmt:
				self.params[ '$format' ] = self.fmt
			
			if self.api_key:
				self.headers[ 'X-API-Key' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = { 'text': self.response.text, }
			
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalHealthData'
			exception.method = "fetch_athena( self, query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='indicator_registry', query_path: str='',
			fmt: str='json', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a WHO GHO retrieval operation.

		Purpose:
		    Select indicator_registry or athena and delegate with applicable query options.

		Args:
		    mode (str): indicator_registry or athena. Defaults to 'indicator_registry'.
		    query_path (str): Nonblank relative query path; leading slashes and surrounding
		        whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
		        rejected. Defaults to an empty string; required for athena mode.
		    fmt (str): Nonblank provider output format passed as $format. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Packaged registry or GHO API response for the selected mode.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'indicator_registry':
				return self.fetch_indicator_registry( time=time )
			
			if self.mode == 'athena':
				return self.fetch_athena( query_path=query_path, fmt=fmt, time=time )
			
			raise ValueError( "Unsupported WHO Global Health mode. Use 'indicator_registry' or "
			                  "'athena'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalHealthData'
			exception.method = "fetch( self, mode: str='indicator_registry', query_path: str='', fmt: str='json', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str,
			parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None:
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
			exception.cause = 'GlobalHealthData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
