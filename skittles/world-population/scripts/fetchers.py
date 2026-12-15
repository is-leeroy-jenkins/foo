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

import io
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

class WorldPopulation( Fetcher ):
	"""WorldPop REST catalog and raster metadata adapter.

	Purpose:
	    Request the configured WorldPop REST catalog, catalog search, or relative asset endpoint
	    and retain JSON or textual content with response metadata.

	Attributes:
	    base_url (Optional[str]): Base provider endpoint URL.
	    stac_url (Optional[str]): Reserved WorldPop STAC base URL; not used by retrieval methods.
	    mode (Optional[str]): Selected retrieval operation.
	    query_text (Optional[str]): Latest catalog search text.
	    asset_path (Optional[str]): Latest normalized relative asset path.
	    page (Optional[int]): Requested one-based search page.
	    page_size (Optional[int]): Requested search page size.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded JSON or HTML/text dictionary.
	    result (Optional[Dict[str, Any]]): Latest packaged response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	stac_url: Optional[ str ]
	mode: Optional[ str ]
	query_text: Optional[ str ]
	asset_path: Optional[ str ]
	page: Optional[ int ]
	page_size: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the WorldPop REST and STAC URLs, catalog mode, first page, page size of 25,
		    content negotiation headers, and a twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://www.worldpop.org/rest'
		self.stac_url = 'https://worldpop.github.io/worldpop-stac'
		self.mode = 'catalog'
		self.query_text = ''
		self.asset_path = ''
		self.page = 1
		self.page_size = 25
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json, text/html, text/plain, */*',
				'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'stac_url', 'mode', 'query_text', 'asset_path', 'page', 'page_size',
				'params', 'payload', 'result', 'response', 'url', 'timeout', 'agents', 'headers',
				'normalize_asset_path', 'validate_page', 'validate_page_size', 'fetch_catalog',
				'search_catalog', 'fetch_raster_metadata', 'fetch', 'create_schema' ]
	
	def normalize_asset_path( self, asset_path: str ) -> str:
		"""Normalize a relative resource path.

		Purpose:
		    Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP
		    or HTTPS URL, or parent-directory markers.

		Args:
		    asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
		        removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.

		Returns:
		    str: Accepted normalized relative path.

		Raises:
		    Error: Raised when the path is missing or fails the path checks.
		"""
		try:
			throw_if( 'asset_path', asset_path )
			
			value = asset_path.strip( ).lstrip( '/' )
			
			if not value:
				raise ValueError( "Argument 'asset_path' cannot be empty!" )
			
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'asset_path must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'asset_path cannot contain parent-directory markers.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = 'normalize_asset_path( self, asset_path: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_page( self, page: int ) -> int:
		"""Validate a search page.

		Purpose:
		    Require a one-based page number of at least one.

		Args:
		    page (int): One-based search page.

		Returns:
		    int: Original accepted page number.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'page', page )

			if page < 1:
				raise ValueError( 'page must be greater than or equal to 1.' )
			
			return page
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = 'validate_page( self, page: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_page_size( self, page_size: int ) -> int:
		"""Validate the search page size.

		Purpose:
		    Enforce the inclusive range from 1 through 500.

		Args:
		    page_size (int): Requested page size from 1 through 500.

		Returns:
		    int: Original accepted page size.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'page_size', page_size )

			if page_size < 1 or page_size > 500:
				raise ValueError( 'page_size must be between 1 and 500.' )
			
			return page_size
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = 'validate_page_size( self, page_size: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def fetch_catalog( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve WorldPop REST catalog content.

		Purpose:
		    Request the REST base URL without query parameters and decode JSON or retain the
		    response under html.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
		        response dictionary.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'catalog'
			throw_if( 'time', time )
			self.timeout = time
			self.url = self.base_url
			self.params = { }
			
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = { 'html': self.response.text }
			
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = 'fetch_catalog( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def search_catalog( self, query: str='', page: int=1, page_size: int=25,
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'query', query )

			
			self.mode = 'search'
			self.query_text = query
			self.page = self.validate_page( page )
			self.page_size = self.validate_page_size( page_size )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/search'
			self.params = { 'q': self.query_text, 'page': self.page, 'page_size': self.page_size }
			
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = { 'text': self.response.text }
			
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = "search_catalog( self, query: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_raster_metadata( self, asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve content for a relative raster asset path.

		Purpose:
		    Normalize the asset path, append it to the REST base URL, and request JSON or textual
		    metadata.

		Args:
		    asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
		        removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
		        response dictionary.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'raster_metadata'
			self.asset_path = self.normalize_asset_path( asset_path )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/{self.asset_path}'
			self.params = { }
			
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = { 'text': self.response.text }
			
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = 'fetch_raster_metadata( self, asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='catalog', query: str='', asset_path: str='',
			page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a WorldPop retrieval operation.

		Purpose:
		    Select catalog, search, or raster_metadata mode and forward relevant arguments.

		Args:
		    mode (str): catalog, search, or raster_metadata. Defaults to 'catalog'.
		    query (str): Search text. Defaults to an empty string; required in search mode.
		    asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
		        removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
		        Defaults to an empty string; required in raster_metadata mode.
		    page (int): One-based search page. Defaults to 1.
		    page_size (int): Search page size from 1 through 500. Defaults to 25.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
		        response dictionary.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			if self.mode == 'catalog':
				return self.fetch_catalog( time=time )
			
			if self.mode == 'search':
				return self.search_catalog( query=query, page=page, page_size=page_size,
					time=time )
			
			if self.mode == 'raster_metadata':
				return self.fetch_raster_metadata( asset_path=asset_path, time=time )
			
			raise ValueError( "Unsupported World Population mode. Use 'catalog', 'search', "
			                  "or 'raster_metadata'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'WorldPopulation'
			exception.method = "fetch( self, mode: str='catalog', query: str='', asset_path: str='', page: int=1, page_size: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'WorldPopulation'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
