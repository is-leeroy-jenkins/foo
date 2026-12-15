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

class HealthData( Fetcher ):
	"""HealthData.gov Socrata-style dataset adapter.

	Purpose:
	    Retrieve dataset metadata or rows through Socrata-style portal endpoints, applying
	    optional SoQL clauses and pagination and sending the configured application token when
	    present.

	Attributes:
	    api_key (Optional[str]): HealthData application token loaded from configuration; sent in
	        X-App-Token when present.
	    base_url (Optional[str]): Template URL for dataset row retrieval.
	    metadata_url (Optional[str]): Template URL for dataset metadata retrieval.
	    domain (Optional[str]): Normalized portal domain.
	    dataset_id (Optional[str]): Normalized dataset identifier.
	    mode (Optional[str]): Selected retrieval operation.
	    select_clause (Optional[str]): Latest SoQL selection expression.
	    where_clause (Optional[str]): Latest SoQL filtering expression.
	    order_clause (Optional[str]): Latest SoQL ordering expression.
	    group_clause (Optional[str]): Latest SoQL grouping expression.
	    limit_value (Optional[int]): Requested row limit.
	    offset_value (Optional[int]): Requested row offset.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest endpoint URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	metadata_url: Optional[ str ]
	domain: Optional[ str ]
	dataset_id: Optional[ str ]
	mode: Optional[ str ]
	select_clause: Optional[ str ]
	where_clause: Optional[ str ]
	order_clause: Optional[ str ]
	group_clause: Optional[ str ]
	limit_value: Optional[ int ]
	offset_value: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure row and metadata endpoint templates, load the HealthData application token,
		    initialize JSON headers, a twenty-second timeout, and paging defaults of 25 rows and
		    zero offset.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.HEALTHDATA_API_KEY
		self.base_url = 'https://{domain}/resource/{dataset}.json'
		self.metadata_url = 'https://{domain}/api/views/{dataset}.json'
		self.domain = 'healthdata.gov'
		self.dataset_id = ''
		self.mode = 'rows'
		self.select_clause = ''
		self.where_clause = ''
		self.order_clause = ''
		self.group_clause = ''
		self.limit_value = 25
		self.offset_value = 0
		self.params = { }
		self.payload = [ ]
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents, }
		
		if self.api_key:
			self.headers[ 'X-App-Token' ] = self.api_key
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'metadata_url', 'domain', 'dataset_id', 'mode',
				'select_clause', 'where_clause', 'order_clause', 'group_clause', 'limit_value',
				'offset_value', 'params', 'payload', 'result', 'response', 'url', 'timeout',
				'agents', 'headers', 'normalize_domain', 'normalize_dataset_id', 'validate_limit',
				'validate_offset', 'fetch_metadata', 'fetch_rows', 'fetch', 'create_schema' ]
	
	def normalize_domain( self, domain: str ) -> str:
		"""Normalize a portal domain.

		Purpose:
		    Strip surrounding whitespace, remove HTTP and HTTPS scheme strings and surrounding
		    slashes, then require a nonempty value containing a dot.

		Args:
		    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
		        dot is required.

		Returns:
		    str: Normalized domain string.

		Raises:
		    Error: Raised when the supplied domain is missing or fails the nonempty and dot checks.
		"""
		try:
			throw_if( 'domain', domain )
			
			value = domain.strip( )
			value = value.replace( 'https://', '' ).replace( 'http://', '' ).strip( '/' )
			
			if not value or '.' not in value:
				raise ValueError( 'domain must be a valid HealthData.gov portal domain.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = 'normalize_domain( self, domain: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def normalize_dataset_id( self, dataset_id: str ) -> str:
		"""Normalize a dataset identifier.

		Purpose:
		    Strip whitespace, remove .json substrings and surrounding slashes, and reject an empty
		    result.

		Args:
		    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
		        removed.

		Returns:
		    str: Normalized dataset identifier.

		Raises:
		    Error: Raised when the identifier is missing or becomes empty.
		"""
		try:
			throw_if( 'dataset_id', dataset_id )
			
			value = dataset_id.strip( )
			value = value.replace( '.json', '' ).strip( '/' )
			
			if not value:
				raise ValueError( 'dataset_id cannot be empty.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = 'normalize_dataset_id( self, dataset_id: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the requested row limit.

		Purpose:
		    Enforce the inclusive range from 1 through 50000.

		Args:
		    limit (int): Requested row count from 1 through 50000.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Error: Raised when the limit is missing or outside the range.
		"""
		try:
			

			throw_if( 'limit', limit )

			if limit < 1 or limit > 50000:
				raise ValueError( 'limit must be between 1 and 50000.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_offset( self, offset: int ) -> int:
		"""Validate the requested row offset.

		Purpose:
		    Reject missing or negative offsets.

		Args:
		    offset (int): Nonnegative row offset.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Error: Raised when the offset is missing or negative.
		"""
		try:
			

			throw_if( 'offset', offset )

			if offset < 0:
				raise ValueError( 'offset must be greater than or equal to 0.' )
			
			return offset
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = 'validate_offset( self, offset: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def fetch_metadata( self, domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve dataset metadata.

		Purpose:
		    Normalize the domain and dataset identifier, construct the metadata endpoint, attach the
		    application token if configured, issue a GET request, and decode JSON.

		Args:
		    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
		        dot is required.
		    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
		        removed.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, empty query parameters, and decoded metadata.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'metadata'
			self.domain = self.normalize_domain( domain )
			self.dataset_id = self.normalize_dataset_id( dataset_id )
			throw_if( 'time', time )
			self.timeout = time
			self.url = self.metadata_url.format( domain=self.domain, dataset=self.dataset_id )
			self.params = { }
			
			
			if self.api_key:
				self.headers[ 'X-App-Token' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.payload = self.response.json( )
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = 'fetch_metadata( self, domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_rows( self, domain: str, dataset_id: str, select: str='', where: str='',
			order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve dataset rows.

		Purpose:
		    Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses,
		    issue a GET request with the configured application token when present, and package the
		    decoded response.

		Args:
		    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
		        dot is required.
		    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
		        removed.
		    select (str): Optional SoQL selection expression. Defaults to an empty string.
		    where (str): Optional SoQL filtering expression. Defaults to an empty string.
		    order (str): Optional SoQL ordering expression. Defaults to an empty string.
		    group (str): Optional SoQL grouping expression. Defaults to an empty string.
		    limit (int): Requested row limit from 1 through 50000. Defaults to 25.
		    offset (int): Nonnegative row offset. Defaults to 0.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, response URL, submitted parameters, decoded data, and count equal
		        to the list length or zero for non-list payloads.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'rows'
			self.domain = self.normalize_domain( domain )
			self.dataset_id = self.normalize_dataset_id( dataset_id )
			self.select_clause = select
			self.where_clause = where
			self.order_clause = order
			self.group_clause = group
			self.limit_value = self.validate_limit( limit )
			self.offset_value = self.validate_offset( offset )
			throw_if( 'time', time )
			self.timeout = time
			
			
			self.url = self.base_url.format( domain=self.domain, dataset=self.dataset_id )
			self.params = { '$limit': self.limit_value, '$offset': self.offset_value, }
			
			if self.select_clause:
				self.params[ '$select' ] = self.select_clause
			
			if self.where_clause:
				self.params[ '$where' ] = self.where_clause
			
			if self.order_clause:
				self.params[ '$order' ] = self.order_clause
			
			if self.group_clause:
				self.params[ '$group' ] = self.group_clause
			
			if self.api_key:
				self.headers[ 'X-App-Token' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.payload = self.response.json( )
			self.result = { 'mode': self.mode, 'url': self.response.url, 'params': self.params,
					'count': len( self.payload ) if isinstance( self.payload, list ) else 0,
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = "fetch_rows( self, domain: str, dataset_id: str, select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='rows', domain: str='healthdata.gov', dataset_id: str='',
			select: str='', where: str='', order: str='', group: str='', limit: int=25,
			offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a dataset retrieval operation.

		Purpose:
		    Select metadata or rows retrieval and forward the corresponding endpoint identifiers and
		    filters.

		Args:
		    mode (str): metadata or rows. Defaults to 'rows'.
		    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
		        dot is required. Defaults to 'healthdata.gov'.
		    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
		        removed. Defaults to an empty string; supply a dataset identifier for either mode.
		    select (str): Optional SoQL selection expression. Defaults to an empty string.
		    where (str): Optional SoQL filtering expression. Defaults to an empty string.
		    order (str): Optional SoQL ordering expression. Defaults to an empty string.
		    group (str): Optional SoQL grouping expression. Defaults to an empty string.
		    limit (int): Requested row limit from 1 through 50000. Defaults to 25.
		    offset (int): Nonnegative row offset. Defaults to 0.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Packaged metadata or row response for the selected operation.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'metadata':
				return self.fetch_metadata( domain=domain, dataset_id=dataset_id, time=time )
			
			if self.mode == 'rows':
				return self.fetch_rows( domain=domain, dataset_id=dataset_id, select=select,
					where=where, order=order, group=group, limit=limit, offset=offset, time=time )
			
			raise ValueError( "Unsupported HealthData mode. Use 'metadata' or 'rows'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HealthData'
			exception.method = "fetch( self, mode: str='rows', domain: str='healthdata.gov', dataset_id: str='', select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'HealthData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
