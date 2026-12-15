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

class InternetArchive( Fetcher ):
	"""Internet Archive advanced-search adapter.

	Purpose:
	    Construct search expressions with optional media-type and collection filters, request
	    selected metadata fields, and return decoded advanced-search results.

	Attributes:
	    url (Optional[str]): Internet Archive advanced-search endpoint.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    keywords (Optional[str]): Latest search expression.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    fields (Optional[List[str]]): Default metadata field list.
	    active_fields (List[str]): Metadata fields selected for the current request.
	    rows (Optional[int]): Requested records per page.
	    page (Optional[int]): One-based result page.
	    sort (Optional[str]): Provider sort expression.
	    media_type (Optional[str]): Optional media-type filter.
	    collection (Optional[str]): Optional collection filter.
	    response (Optional[Response]): Latest HTTP response.
	    agents (Optional[str]): Configured HTTP user-agent.
	"""
	keywords: Optional[ str ]
	url: Optional[ str ]
	response: Optional[ Response ]
	fields: Optional[ List[ str ] ]
	active_fields: List[ str ]
	rows: Optional[ int ]
	page: Optional[ int ]
	sort: Optional[ str ]
	media_type: Optional[ str ]
	collection: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the advanced-search endpoint, JSON headers, default metadata fields, ten rows
		    per page, first page, descending download sort, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.url = 'https://archive.org/advancedsearch.php'
		self.headers = { }
		self.timeout = 20
		self.keywords = ''
		self.params = { }
		self.fields = [ 'identifier', 'title', 'creator', 'mediatype', 'collection', 'publicdate',
				'description' ]
		self.active_fields = self.fields
		self.rows = 10
		self.page = 1
		self.sort = 'downloads desc'
		self.media_type = ''
		self.collection = ''
		self.response = None
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'keywords', 'url', 'timeout', 'headers', 'fields', 'rows', 'page', 'sort',
				'media_type', 'collection', 'params', 'agents', 'fetch', 'create_schema' ]
	
	def validate_rows( self, rows: int ) -> int:
		"""Validate records per page.

		Purpose:
		    Enforce the inclusive range from 1 through 100.

		Args:
		    rows (int): Requested rows from 1 through 100.

		Returns:
		    int: Original accepted row count.

		Raises:
		    Error: Raised when the row count is missing or outside the range.
		"""
		try:
			throw_if( 'rows', rows )
			if rows < 1 or rows > 100:
				raise ValueError( 'rows must be between 1 and 100.' )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'InternetArchive'
			exception.method = 'validate_rows( self, rows: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_page( self, page: int ) -> int:
		"""Validate the result page.

		Purpose:
		    Require a page number of at least one.

		Args:
		    page (int): One-based result page.

		Returns:
		    int: Original accepted page number.

		Raises:
		    Error: Raised when the page is missing or below one.
		"""
		try:

			throw_if( 'page', page )

			if page < 1:
				raise ValueError( 'page must be greater than or equal to 1.' )
			
			return page
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'InternetArchive'
			exception.method = 'validate_page( self, page: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def build_query( self, keywords: str, media_type: str='', collection: str='' ) -> str:
		"""Construct an advanced-search expression.

		Purpose:
		    Wrap the stripped keyword expression in parentheses and append nonblank media-type and
		    collection clauses using AND.

		Args:
		    keywords (str): Nonblank Internet Archive search expression.
		    media_type (str): Optional media-type filter. Defaults to an empty string.
		    collection (str): Optional collection filter. Defaults to an empty string.

		Returns:
		    str: Combined Internet Archive search expression.

		Raises:
		    Error: Raised when validation or query construction fails.
		"""
		try:
			throw_if( 'keywords', keywords )
			
			parts: List[ str ] = [ f'({keywords.strip( )})' ]
			
			if media_type and media_type.strip( ):
				parts.append( f'AND mediatype:({media_type.strip( )})' )
			
			if collection and collection.strip( ):
				parts.append( f'AND collection:({collection.strip( )})' )
			
			return ' '.join( parts )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'InternetArchive'
			exception.method = "build_query( self, keywords: str, media_type: str='', collection: str='' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, keywords: str, fields: List[ str ] | None = None, rows: int=10,
			page: int=1, sort: str='downloads desc', media_type: str='', collection: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Search Internet Archive metadata.

		Purpose:
		    Validate paging, select default or caller-supplied fields, construct the search
		    expression, request JSON, and return it with operation metadata.

		Args:
		    keywords (str): Nonblank Internet Archive search expression.
		    fields (List[str] | None): Nonempty list of metadata fields; defaults to None to use
		        instance defaults.
		    rows (int): Records per page from 1 through 100. Defaults to 10.
		    page (int): One-based page number of at least 1. Defaults to 1.
		    sort (str): Provider sort expression. Defaults to 'downloads desc'.
		    media_type (str): Optional media-type filter. Defaults to an empty string.
		    collection (str): Optional collection filter. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Advanced-search mode, endpoint URL, request parameters, and decoded JSON
		        data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'keywords', keywords )
			self.keywords = keywords
			

			throw_if( 'time', time )
			self.timeout = time
			self.rows = self.validate_rows( rows )
			self.page = self.validate_page( page )
			self.sort = sort
			self.media_type = media_type
			self.collection = collection
			
			if fields is None:
				self.active_fields = self.fields
			else:
				throw_if( 'fields', fields )
				self.active_fields = fields
			
			query_text = self.build_query( keywords=self.keywords, media_type=self.media_type,
				collection=self.collection )
			
			self.params = { 'q': query_text, 'fl[]': self.active_fields, 'rows': self.rows,
					'page': self.page, 'sort[]': self.sort, 'output': 'json' }
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			payload = self.response.json( ) or { }
			
			return { 'mode': 'advanced_search', 'url': self.url, 'params': self.params,
					'data': payload }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'InternetArchive'
			exception.method = "fetch( self, keywords: str, fields: List[ str ] | None = None, rows: int=10, page: int = 1, sort: str='downloads desc', media_type: str='', collection: str='', time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'InternetArchive'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
