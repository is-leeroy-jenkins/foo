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

class GovData( Fetcher ):
	"""U.S. Government Publishing Office GovInfo API adapter.

	Purpose:
	    Search GovInfo publications, retrieve package summaries, and list collection packages
	    using the configured API key and provider pagination controls.

	Attributes:
	    api_key (Optional[str]): GovInfo API key loaded from configuration.
	    base_url (Optional[str]): Base service URL.
	    url (Optional[str]): Latest endpoint URL.
	    params (Optional[Dict[str, Any]]): Latest query parameters, including the API key.
	    payload (Optional[Dict[str, Any]]): Latest search POST body or empty dictionary for GET
	        requests.
	    result (Optional[Dict[str, Any]]): Latest packaged GovInfo response.
	    mode (Optional[str]): Selected retrieval operation.
	    query (Optional[str]): Latest search query.
	    page_size (Optional[int]): Requested page size.
	    offset_mark (Optional[str]): Provider pagination cursor.
	    sort_field (Optional[str]): Search sort field.
	    sort_order (Optional[str]): Search sort direction.
	    package_id (Optional[str]): Requested GovInfo package identifier.
	    collection (Optional[str]): Requested GovInfo collection code.
	    start_date (Optional[str]): Collection start-date path value.
	    response (Optional[Response]): Latest HTTP response.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    agents (Optional[str]): Configured HTTP user-agent.
	    timeout (Optional[int]): Request timeout in seconds.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	query: Optional[ str ]
	page_size: Optional[ int ]
	offset_mark: Optional[ str ]
	sort_field: Optional[ str ]
	sort_order: Optional[ str ]
	package_id: Optional[ str ]
	collection: Optional[ str ]
	start_date: Optional[ str ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the GovInfo API key from configuration and initialize JSON headers, search
		    defaults, pagination cursor, and empty request state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.GOVINFO_API_KEY
		self.base_url = 'https://api.govinfo.gov'
		self.url = None
		self.params = { }
		self.payload = { }
		self.result = { }
		self.mode = 'search'
		self.query = ''
		self.page_size = 10
		self.offset_mark = '*'
		self.sort_field = 'score'
		self.sort_order = 'DESC'
		self.package_id = ''
		self.collection = ''
		self.start_date = ''
		self.response = None
		self.headers = { 'Accept': 'application/json', 'Content-Type': 'application/json',
				'User-Agent': cfg.AGENTS }
		self.agents = cfg.AGENTS
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'url', 'params', 'payload', 'result', 'mode', 'query',
				'page_size', 'offset_mark', 'sort_field', 'sort_order', 'package_id', 'collection',
				'start_date', 'response', 'headers', 'agents', 'validate_page_size',
				'validate_sort_field', 'validate_sort_order', 'fetch_search',
				'fetch_package_summary', 'fetch_collection', 'fetch', 'create_schema' ]
	
	def validate_page_size( self, page_size: int ) -> int:
		"""Validate the requested page size.

		Purpose:
		    Check the requested page size against the inclusive range from 1 to 1000.

		Args:
		    page_size (int): Requested page size, from 1 through 1000.

		Returns:
		    int: Original accepted page size.

		Raises:
		    Error: Raised when the page size is missing or outside the range.
		"""
		try:
			

			throw_if( 'page_size', page_size )

			if page_size < 1 or page_size > 1000:
				raise ValueError( 'page_size must be between 1 and 1000.' )
			
			return page_size
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = 'validate_page_size( self, page_size: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_sort_field( self, sort_field: str ) -> str:
		"""Validate a GovInfo search sort field.

		Purpose:
		    Accept only score or lastModified.

		Args:
		    sort_field (str): score or lastModified.

		Returns:
		    str: Original accepted sort field.

		Raises:
		    Error: Raised when the field is missing or unsupported.
		"""
		try:
			throw_if( 'sort_field', sort_field )
			value = sort_field
			allowed = { 'score', 'lastModified' }
			
			if value not in allowed:
				raise ValueError( "Unsupported sort field. Use 'score' or 'lastModified'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = 'validate_sort_field( self, sort_field: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_sort_order( self, sort_order: str ) -> str:
		"""Validate a GovInfo search sort direction.

		Purpose:
		    Accept only ASC or DESC.

		Args:
		    sort_order (str): ASC or DESC.

		Returns:
		    str: Original accepted sort direction.

		Raises:
		    Error: Raised when the direction is missing or unsupported.
		"""
		try:
			throw_if( 'sort_order', sort_order )
			value = sort_order
			allowed = { 'ASC', 'DESC' }
			
			if value not in allowed:
				raise ValueError( "Unsupported sort order. Use 'ASC' or 'DESC'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = 'validate_sort_order( self, sort_order: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def fetch_search( self, query: str, page_size: int=10, offset_mark: str='*',
			sort_field: str = 'score', sort_order: str='DESC',
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Dict[str, Any]: Mode, URL, query parameters (including the API key), request payload,
		        and decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'query', query )
			throw_if( 'offset_mark', offset_mark )

			
			self.mode = 'search'
			self.query = query
			self.page_size = self.validate_page_size( page_size )
			self.offset_mark = offset_mark
			self.sort_field = self.validate_sort_field( sort_field )
			self.sort_order = self.validate_sort_order( sort_order )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/search'
			self.params = { 'api_key': self.api_key }
			self.payload = { 'query': self.query, 'pageSize': self.page_size,
					'offsetMark': self.offset_mark,
					'sorts': [ { 'field': self.sort_field, 'sortOrder': self.sort_order } ] }
			
			self.response = requests.post( url=self.url, params=self.params, json=self.payload,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'api_key' },
					'payload': self.payload, 'data': self.response.json( ) }
			
			return self.result
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = "fetch_search( self, query: str, page_size: int=10, offset_mark: str='*', sort_field: str = 'score', sort_order: str='DESC', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_package_summary( self, package_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve a GovInfo package summary.

		Purpose:
		    Request the package summary endpoint by package identifier and package its decoded
		    response.

		Args:
		    package_id (str): Nonblank GovInfo package identifier.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, query parameters (including the API key), request payload,
		        and decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'package_id', package_id )

			
			self.mode = 'package_summary'
			self.package_id = package_id
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/packages/{self.package_id}/summary'
			self.params = { 'api_key': self.api_key }
			self.payload = { }
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'api_key' },
					'payload': self.payload, 'data': self.response.json( ) }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = 'fetch_package_summary( self, package_id: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_collection( self, collection: str, start_date: str, page_size: int=10,
			offset_mark: str='*', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve GovInfo collection packages.

		Purpose:
		    Build the collection endpoint using the collection code and start-date path value,
		    attach pagination parameters, and package the decoded response.

		Args:
		    collection (str): Nonblank collection code.
		    start_date (str): Nonblank start-date path value passed to GovInfo.
		    page_size (int): Requested page size from 1 through 1000. Defaults to 10.
		    offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, query parameters (including the API key), request payload,
		        and decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'collection', collection )
			throw_if( 'start_date', start_date )
			throw_if( 'offset_mark', offset_mark )

			
			self.mode = 'collection'
			self.collection = collection
			self.start_date = start_date
			self.page_size = self.validate_page_size( page_size )
			self.offset_mark = offset_mark
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/collections/{self.collection}/{self.start_date}'
			self.params = { 'pageSize': self.page_size, 'offsetMark': self.offset_mark,
					'api_key': self.api_key }
			self.payload = { }
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'api_key' },
					'payload': self.payload, 'data': self.response.json( ) }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = "fetch_collection( self, collection: str, start_date: str, page_size: int=10, offset_mark: str='*', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='search', query: str='', page_size: int=10, offset_mark: str = '*',
			sort_field: str='score', sort_order: str='DESC', package_id: str='',
			collection: str='', start_date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a GovInfo retrieval operation.

		Purpose:
		    Select search, package_summary, or collection and delegate with applicable arguments.

		Args:
		    mode (str): search, package_summary, or collection. Defaults to 'search'.
		    query (str): Search expression. Defaults to an empty string; required in search mode.
		    page_size (int): Requested page size from 1 through 1000. Defaults to 10.
		    offset_mark (str): Nonblank pagination cursor. Defaults to '*'.
		    sort_field (str): score or lastModified. Defaults to 'score'.
		    sort_order (str): ASC or DESC. Defaults to 'DESC'.
		    package_id (str): Package identifier. Defaults to an empty string; required in
		        package_summary mode.
		    collection (str): Collection code. Defaults to an empty string; required in collection
		        mode.
		    start_date (str): Collection start-date path value. Defaults to an empty string;
		        required in collection mode.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, query parameters (including the API key), request payload,
		        and decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			
			if self.mode == 'search':
				return self.fetch_search( query=query, page_size=page_size,
					offset_mark=offset_mark, sort_field=sort_field, sort_order=sort_order,
					time=time )
			
			if self.mode == 'package_summary':
				return self.fetch_package_summary( package_id=package_id, time=time )
			
			if self.mode == 'collection':
				return self.fetch_collection( collection=collection, start_date=start_date,
					page_size=page_size, offset_mark=offset_mark, time=time )
			
			raise ValueError( "Unsupported GovInfo mode. Use 'search', 'package_summary', or "
			                  "'collection'." )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GovData'
			exception.method = "fetch( self, mode: str='search', query: str='', page_size: int=10, offset_mark: str = '*', sort_field: str='score', sort_order: str='DESC', package_id: str='', collection: str = '', start_date: str='', time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'GovData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
