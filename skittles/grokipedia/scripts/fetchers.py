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


from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from grokipedia_api import GrokipediaClient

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

class Grokipedia( Fetcher ):
	"""Grokipedia search and page retrieval adapter.

	Purpose:
	    Invoke GrokipediaClient search and get_page operations and package their responses with
	    request metadata and a configured-key indicator.

	Attributes:
	    api_key (Optional[str]): Configured xAI API key used only for the configuration indicator
	        in this wrapper.
	    url (Optional[str]): Symbolic Grokipedia client operation identifier.
	    client (Optional[GrokipediaClient]): GrokipediaClient instance created for the latest
	        operation.
	    query (Optional[str]): Latest search text.
	    page (Optional[str]): Latest requested page identifier.
	    response (Optional[Dict[str, Any]]): Latest raw GrokipediaClient response.
	    params (Optional[Dict[str, Any]]): Latest client operation arguments.
	    result (Optional[Dict[str, Any]]): Latest packaged client response.
	    limit (Optional[int]): Requested search result count.
	    offset (Optional[int]): Requested search offset.
	    include_content (Optional[bool]): Page content inclusion flag.
	    headers (Optional[Dict[str, Any]]): Reserved HTTP headers, initialized empty.
	    timeout (Optional[int]): Reserved timeout, initialized to 20; not forwarded to the
	        client.
	"""
	api_key: Optional[ str ]
	client: Optional[ GrokipediaClient ]
	query: Optional[ str ]
	page: Optional[ str ]
	limit: Optional[ int ]
	offset: Optional[ int ]
	include_content: Optional[ bool ]
	response: Optional[ Dict[ str, Any ] ]
	params: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured xAI key and initialize empty client and response state, search limit
		    of twelve, zero offset, and page-content inclusion.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.XAI_API_KEY
		self.url = None
		self.client = None
		self.query = ''
		self.page = ''
		self.response = None
		self.params = { }
		self.result = { }
		self.limit = 12
		self.offset = 0
		self.include_content = True
		self.headers = { }
		self.timeout = 20
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'client', 'query', 'page', 'limit', 'offset', 'include_content',
				'response', 'params', 'result', 'fetch_search', 'fetch_page', 'fetch',
				'create_schema' ]
	
	def fetch_search( self, query: str, limit: int=12, offset: int=0 ) -> Dict[ str, Any ] | None:
		"""Search Grokipedia pages.

		Purpose:
		    Validate required search arguments, instantiate GrokipediaClient without explicit
		    credentials, invoke search, and package its response.

		Args:
		    query (str): Nonblank Grokipedia search text.
		    limit (int): Requested search result count. Defaults to 12.
		    offset (int): Search result offset. Defaults to 0.

		Returns:
		    Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
		        configuration indicator, and client response.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'query', query )
			self.query = query
			throw_if( 'limit', limit )
			self.limit = limit
			throw_if( 'offset', offset )
			self.offset = offset
			self.client = GrokipediaClient( )
			self.url = 'grokipedia.search'
			self.params = { 'query': self.query, 'limit': self.limit, 'offset': self.offset }
			self.response = self.client.search( query=self.query, limit=self.limit,
				offset=self.offset )
			
			self.result = { 'mode': 'search', 'url': self.url, 'params': self.params,
					'api_key_configured': bool( ( self.api_key or '' ).strip( ) ),
					'data': self.response }
			
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Grokipedia'
			exception.method = 'fetch_search( self, query: str, limit: int=12, offset: int=0 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_page( self, page: str, include_content: bool=True ) -> Dict[ str, Any ] | None:
		"""Retrieve a Grokipedia page.

		Purpose:
		    Validate the page and content flag, instantiate GrokipediaClient without explicit
		    credentials, invoke get_page, and package its response.

		Args:
		    page (str): Nonblank page identifier passed to get_page.
		    include_content (bool): Request page content. Defaults to True.

		Returns:
		    Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
		        configuration indicator, and client response.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'include_content', include_content )

			throw_if( 'page', page )
			self.page = page
			self.include_content = include_content
			self.client = GrokipediaClient( )
			self.url = 'grokipedia.get_page'
			self.params = { 'page': self.page, 'include_content': self.include_content }
			self.response = self.client.get_page( self.page, include_content=self.include_content )
			self.result = { 'mode': 'page', 'url': self.url, 'params': self.params,
					'api_key_configured': bool( ( self.api_key or '' ).strip( ) ),
					'data': self.response }
			
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Grokipedia'
			exception.method = 'fetch_page( self, page: str, include_content: bool=True ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='search', query: str='', page: str='', limit: int=12, offset: int=0,
			include_content: bool=True ) -> Dict[ str, Any ] | None:
		"""Dispatch a Grokipedia retrieval operation.

		Purpose:
		    Select search or page retrieval and forward the relevant arguments.

		Args:
		    mode (str): search or page. Defaults to 'search'.
		    query (str): Nonblank Grokipedia search text. Defaults to an empty string; required in
		        search mode.
		    page (str): Nonblank page identifier passed to get_page. Defaults to an empty string;
		        required in page mode.
		    limit (int): Requested search result count. Defaults to 12.
		    offset (int): Search result offset. Defaults to 0.
		    include_content (bool): Request page content. Defaults to True.

		Returns:
		    Dict[str, Any]: Mode, client operation identifier, submitted arguments, API-key
		        configuration indicator, and client response.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			mode_value = mode
			if mode_value == 'search':
				return self.fetch_search( query=query, limit=limit, offset=offset )
			
			if mode_value == 'page':
				return self.fetch_page( page=page, include_content=include_content )
			
			raise ValueError( "Unsupported Grokipedia mode. Use 'search' or 'page'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Grokipedia'
			exception.method = "fetch( self, mode: str='search', query: str='', page: str='', limit: int=12, offset: int=0, include_content: bool=True ) -> Dict[ str, Any ] | None"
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
			
			return { 'name': function.strip( ), 'description': (f'{description.strip( )} '
			                                                    f'This function uses the '
			                                                    f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Grokipedia'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
