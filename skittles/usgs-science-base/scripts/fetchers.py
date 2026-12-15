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

class USGSScienceBase( Fetcher ):
	"""USGS ScienceBase catalog retrieval adapter.

	Purpose:
	    Search ScienceBase items or retrieve a single item, validate catalog paths and
	    pagination, and package shaped metadata and raw records.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    item_id (Optional[str]): Requested ScienceBase item identifier.
	    query_text (Optional[str]): Latest search expression.
	    max_items (Optional[int]): Requested maximum number of records.
	    offset (Optional[int]): Requested pagination offset.
	    fields (Optional[str]): Requested provider field-selection expression.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Dict[str, Any]]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	mode: Optional[ str ]
	endpoint: Optional[ str ]
	item_id: Optional[ str ]
	query_text: Optional[ str ]
	max_items: Optional[ int ]
	offset: Optional[ int ]
	fields: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the ScienceBase catalog base URL, items mode, default maximum of 25 records,
		    zero offset, JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://www.sciencebase.gov/catalog'
		self.mode = 'items'
		self.endpoint = None
		self.item_id = ''
		self.query_text = ''
		self.max_items = 25
		self.offset = 0
		self.fields = ''
		self.params = { }
		self.payload = { }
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
		return [ 'base_url', 'mode', 'endpoint', 'item_id', 'query_text', 'max_items', 'offset',
				'fields', 'params', 'payload', 'result', 'response', 'url', 'timeout', 'agents',
				'headers', 'validate_endpoint', 'validate_max_items', 'validate_offset',
				'coalesce_records', 'shape_item_rows', 'shape_single_item', 'summarize_rows',
				'package_response', 'request', 'fetch_items', 'fetch_item', 'fetch',
				'create_schema' ]
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate a relative ScienceBase endpoint.

		Purpose:
		    Trim surrounding whitespace and slashes, reject full HTTP(S) URLs and parent-directory
		    markers, and require items or a single nonempty item ID path without query or fragment.

		Args:
		    endpoint (str): Relative path 'items' or 'item/{id}', with one nonempty ID segment and
		        no query, fragment, or parent-directory marker.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Error: Raised when endpoint validation fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			
			value = endpoint.strip( ).strip( '/' )
			
			if not value:
				raise ValueError( 'endpoint cannot be empty.' )
			
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'endpoint must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'endpoint cannot contain parent-directory markers.' )
			
			if value != 'items' and (not value.startswith( 'item/' ) or not value[ 5: ] or '/' in value[ 5: ] or '?' in value or '#' in value):
				raise ValueError( "endpoint must be 'items' or 'item/{id}'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_max_items( self, max_items: int ) -> int:
		"""Validate the requested maximum record count.

		Purpose:
		    Require a multiple of five from 5 through 1000.

		Args:
		    max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.

		Returns:
		    int: Original accepted record count.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'max_items', max_items )

			if max_items < 5 or max_items > 1000 or max_items % 5 != 0:
				raise ValueError( 'max_items must be a multiple of 5 between 5 and 1000.' )
			
			return max_items
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'validate_max_items( self, max_items: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_offset( self, offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Require a multiple of five from 0 through 150000.

		Args:
		    offset (int): Pagination offset, a multiple of five from 0 through 150000.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'offset', offset )

			if offset < 0 or offset > 150000 or offset % 5 != 0:
				raise ValueError( 'offset must be a multiple of 5 between 0 and 150000.' )
			
			return offset
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'validate_offset( self, offset: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under items, results, or
		    data in a dictionary payload, or wrap a standalone dictionary. Return an empty list for
		    other payloads.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted dictionary records.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			if payload is None:
				return [ ]
			
			if isinstance( payload, list ):
				return [ item for item in payload if isinstance( item, dict ) ]
			
			if not isinstance( payload, dict ):
				return [ ]
			
			for key in [ 'items', 'results', 'data' ]:
				value = payload.get( key, None )
				
				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]
			
			return [ payload ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_single_item( self, item: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Shape a ScienceBase item.

		Purpose:
		    Extract item metadata, flag non-None spatial metadata, count file, web-link and contact
		    lists, and retain the raw item. Non-dictionary input is replaced with an empty
		    dictionary.

		Args:
		    item (Dict[str, Any]): Decoded ScienceBase item dictionary.

		Returns:
		    Dict[str, Any]: Item ID, title, type, updated date, summary, spatial flag, counts, and
		        raw item.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			if not isinstance( item, dict ):
				item = { }
			
			files = item.get( 'files', [ ] ) or [ ]
			file_count = len( files ) if isinstance( files, list ) else 0
			
			web_links = item.get( 'webLinks', [ ] ) or [ ]
			link_count = len( web_links ) if isinstance( web_links, list ) else 0
			
			contacts = item.get( 'contacts', [ ] ) or [ ]
			contact_count = len( contacts ) if isinstance( contacts, list ) else 0
			
			return { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
					'Type': item.get( 'itemType', '' ),
					'Updated': (item.get( 'dateUpdated', None ) or item.get( 'lastUpdated', '' )),
					'Summary': (item.get( 'summary', None ) or item.get( 'body', '' )),
					'Has Spatial Metadata': item.get( 'spatial', None ) is not None,
					'File Count': file_count, 'Web Link Count': link_count,
					'Contact Count': contact_count, 'Raw Item': item }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'shape_single_item( self, item: Dict[ str, Any ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_item_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape ScienceBase item records.

		Purpose:
		    Apply single-item shaping to each supplied record.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Shaped ScienceBase item rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				rows.append( self.shape_single_item( item ) )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'shape_item_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped ScienceBase records.

		Purpose:
		    Count rows and rows with spatial metadata, and retain the first title and type.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_title, first_type, and spatial_count.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_title = ''
			first_type = ''
			spatial_count = 0
			
			for row in rows or [ ]:
				if row.get( 'Has Spatial Metadata', False ):
					spatial_count += 1
			
			if rows:
				first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
				first_type = str( rows[ 0 ].get( 'Type', '' ) or '' )
			
			return { 'count': count, 'first_title': first_title, 'first_type': first_type,
					'spatial_count': spatial_count }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped provider records.

		Purpose:
		    Combine the retained operation and request metadata with row summary statistics, shaped
		    rows, and the raw response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a ScienceBase catalog request.

		Purpose:
		    Validate the relative endpoint and optional dictionary, omit None and blank strings,
		    issue a GET request, require a JSON object, and reject provider errors or integer status
		    values of at least 400.

		Args:
		    endpoint (str): Relative path 'items' or 'item/{id}', with one nonempty ID segment and
		        no query, fragment, or parent-directory marker.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			
			self.endpoint = self.validate_endpoint( endpoint )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { }
			
			
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			for key, value in (params or { }).items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'ScienceBase returned an invalid JSON payload.' )
			if self.payload.get( 'error' ) or self.payload.get( 'errors' ) or (isinstance( self.payload.get( 'status' ), int ) and self.payload[ 'status' ] >= 400):
				raise ValueError( 'ScienceBase returned an API error.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_items( self, q: str='', max_items: int=25, offset: int=0, fields: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Search ScienceBase catalog items.

		Purpose:
		    Validate pagination, request JSON with optional query and fields, extract records, and
		    package shaped item rows.

		Args:
		    q (str): Optional search expression. Defaults to an empty string.
		    max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
		        Defaults to 25.
		    offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
		        0.
		    fields (str): Optional provider field-selection expression. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'items'
			self.query_text = q
			self.max_items = self.validate_max_items( max_items )
			self.offset = self.validate_offset( offset )
			self.fields = fields
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='items', params={ 'q': self.query_text, 'max': self.max_items,
					'offset': self.offset, 'fields': self.fields, 'format': 'json' }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_item_rows( records )
			return self.package_response( rows )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = "fetch_items( self, q: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_item( self, item_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve a single ScienceBase catalog item.

		Purpose:
		    Require an item identifier, request its catalog path, shape the decoded item, and
		    package one row.

		Args:
		    item_id (str): Nonblank ScienceBase item identifier.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'item_id', item_id )

			self.mode = 'item'
			self.item_id = item_id
			throw_if( 'time', time )
			self.timeout = time
			self.request( endpoint=f'item/{self.item_id}', params={ }, time=self.timeout )
			detail = self.shape_single_item( self.payload or { } )
			return self.package_response( [ detail ] )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = 'fetch_item( self, item_id: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='items', q: str='', item_id: str='', max_items: int=25,
			offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a ScienceBase retrieval operation.

		Purpose:
		    Select items search or individual item retrieval and forward relevant parameters.

		Args:
		    mode (str): items or item. Defaults to 'items'.
		    q (str): Optional search expression. Defaults to an empty string.
		    item_id (str): Item identifier. Defaults to an empty string; required in item mode.
		    max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
		        Defaults to 25.
		    offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
		        0.
		    fields (str): Optional provider field-selection expression. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			if self.mode == 'items':
				return self.fetch_items( q=q, max_items=max_items, offset=offset, fields=fields,
					time=time )
			
			if self.mode == 'item':
				return self.fetch_item( item_id=item_id, time=time )
			
			raise ValueError( "Unsupported ScienceBase mode. Use 'items' or 'item'." )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSScienceBase'
			exception.method = "fetch( self, mode: str='items', q: str='', item_id: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'USGSScienceBase'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
