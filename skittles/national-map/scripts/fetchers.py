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

class USGSTheNationalMap( Fetcher ):
	"""USGS The National Map TNMAccess adapter.

	Purpose:
	    Retrieve dataset metadata and product search results through TNMAccess v1, apply
	    geographic and paging filters, and shape records with download and metadata URLs.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    dataset (Optional[str]): Requested dataset identifier or filter.
	    query_text (Optional[str]): Latest search expression.
	    bbox (Optional[str]): Normalized geographic bounding-box string.
	    prod_formats (Optional[str]): Requested product format filter.
	    max_items (Optional[int]): Requested maximum number of records.
	    offset (Optional[int]): Requested pagination offset.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded provider response.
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
	dataset: Optional[ str ]
	query_text: Optional[ str ]
	bbox: Optional[ str ]
	prod_formats: Optional[ str ]
	max_items: Optional[ int ]
	offset: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the TNMAccess v1 base URL, products mode, default maximum of 25 records, zero
		    offset, JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://tnmaccess.nationalmap.gov/api/v1'
		self.mode = 'products'
		self.endpoint = None
		self.dataset = ''
		self.query_text = ''
		self.bbox = ''
		self.prod_formats = ''
		self.max_items = 25
		self.offset = 0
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
		return [ 'base_url', 'mode', 'endpoint', 'dataset', 'query_text', 'bbox', 'prod_formats',
				'max_items', 'offset', 'params', 'payload', 'result', 'response', 'url', 'timeout',
				'agents', 'headers', 'validate_endpoint', 'validate_max_items', 'validate_offset',
				'validate_bbox', 'coalesce_records', 'shape_dataset_rows', 'shape_product_rows',
				'summarize_rows', 'package_response', 'request', 'fetch_datasets',
				'fetch_products',
				'fetch', 'create_schema' ]
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate a TNMAccess endpoint.

		Purpose:
		    Accept only datasets or products without changing the supplied value.

		Args:
		    endpoint (str): datasets or products.

		Returns:
		    str: Original accepted endpoint.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			
			value = endpoint
			allowed = { 'datasets', 'products' }
			
			if value not in allowed:
				raise ValueError( "endpoint must be 'datasets' or 'products'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_max_items( self, max_items: int ) -> int:
		"""Validate the maximum record count.

		Purpose:
		    Enforce the inclusive range from 1 through 500.

		Args:
		    max_items (int): Requested maximum record count from 1 through 500.

		Returns:
		    int: Original accepted record count.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'max_items', max_items )

			if max_items < 1 or max_items > 500:
				raise ValueError( 'max_items must be between 1 and 500.' )
			
			return max_items
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'validate_max_items( self, max_items: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_offset( self, offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Enforce the inclusive range from 0 through 10000.

		Args:
		    offset (int): Pagination offset from 0 through 10000.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'offset', offset )

			if offset < 0 or offset > 10000:
				raise ValueError( 'offset must be between 0 and 10000.' )
			
			return offset
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'validate_offset( self, offset: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_bbox( self, bbox: str ) -> str:
		"""Validate and serialize geographic bounds.

		Purpose:
		    Allow an empty selection; otherwise parse four finite coordinates, check geographic
		    ranges and strict axis ordering, and serialize the numeric values.

		Args:
		    bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
		        -180 through 180 and latitude within -90 through 90, with strictly increasing
		        bounds.

		Returns:
		    str: Comma-separated floating-point bounds, or an empty string.

		Raises:
		    Error: Raised when the bounds cannot be parsed or violate geographic constraints.
		"""
		try:
			value = ( bbox or '' ).strip( )
			
			if not value:
				return ''
			
			parts = [ part.strip( ) for part in value.split( ',' ) ]
			
			if len( parts ) != 4:
				raise ValueError( 'bbox must use minx,miny,maxx,maxy format.' )
			
			numbers = [ float( part ) for part in parts ]
			if not all( math.isfinite( number ) for number in numbers ):
				raise ValueError( 'bbox coordinates must be finite.' )
			minx, miny, maxx, maxy = numbers
			if not (-180 <= minx <= 180 and -180 <= maxx <= 180):
				raise ValueError( 'bbox longitude must be between -180 and 180.' )
			if not (-90 <= miny <= 90 and -90 <= maxy <= 90):
				raise ValueError( 'bbox latitude must be between -90 and 90.' )
			
			if minx >= maxx:
				raise ValueError( 'bbox minx must be less than maxx.' )
			
			if miny >= maxy:
				raise ValueError( 'bbox miny must be less than maxy.' )
			
			return ','.join( [ str( number ) for number in numbers ] )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'validate_bbox( self, bbox: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under items, datasets, data,
		    results, or products in a dictionary payload, or wrap a standalone dictionary. Return an
		    empty list for other payloads.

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
			
			for key in [ 'items', 'datasets', 'data', 'results', 'products' ]:
				value = payload.get( key, None )
				
				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]
			
			return [ payload ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_dataset_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape dataset metadata records.

		Purpose:
		    Extract dataset identifier, tag, name, category, type, and description using alternate
		    provider field names.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented dataset metadata rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ), 'Dataset': (
						item.get( 'sbDatasetTag', None ) or item.get( 'dataset', None ) or
						item.get( 'tag', '' )),
						'Name': (item.get( 'sbDatasetName', None ) or item.get( 'name', '' )),
						'Category': item.get( 'category', '' ), 'Type': item.get( 'type', '' ),
						'Description': (
								item.get( 'description', None ) or item.get( 'summary', '' )) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'shape_dataset_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_product_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape product metadata records.

		Purpose:
		    Extract title, dataset, format, publication date, size, download and metadata URLs, and
		    bounding box using alternate provider field names.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented product rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				download_url = (
						item.get( 'downloadURL', None ) or item.get( 'downloadUrl', None ) or
						item.get( 'url', '' ))
				meta_url = (
						item.get( 'metaUrl', None ) or item.get( 'metadataUrl', None ) or
						item.get( 'metaURL', '' ))
				bbox = (
						item.get( 'bbox', None ) or item.get( 'boundingBox', None ) or item.get(
					'extent', '' ))
				
				rows.append( { 'Title': (
						item.get( 'title', None ) or item.get( 'name', None ) or item.get(
					'displayName', '' )),
						'Dataset': (
								item.get( 'dataset', None ) or item.get( 'datasets', None ) or
								item.get( 'sourceDataSet', '' )),
						'Product Format': (
								item.get( 'format', None ) or item.get( 'prodFormat', None ) or
								item.get( 'productFormat', '' )),
						'Publication Date': (
								item.get( 'publicationDate', None ) or item.get( 'dateCreated',
							None ) or item.get( 'lastUpdated', '' )),
						'Size': (
								item.get( 'size', None ) or item.get( 'filesize', None ) or
								item.get( 'fileSize', '' )),
						'Download URL': download_url, 'Metadata URL': meta_url,
						'Bounding Box': bbox } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'shape_product_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped TNM records.

		Purpose:
		    Count rows and retain the first row's title, name or dataset and its dataset field.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_title, and first_dataset.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_title = ''
			first_dataset = ''
			
			if rows:
				first_title = str(
					rows[ 0 ].get( 'Title', '' ) or rows[ 0 ].get( 'Name', '' ) or rows[
						0 ].get( 'Dataset', '' ) or '' )
				first_dataset = str( rows[ 0 ].get( 'Dataset', '' ) or '' )
			
			return { 'count': count, 'first_title': first_title, 'first_dataset': first_dataset }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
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
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Execute a TNMAccess request.

		Purpose:
		    Validate endpoint and parameter dictionary, omit None and blank strings, issue a GET
		    request, require JSON list or object, and reject reported provider errors.

		Args:
		    endpoint (str): datasets or products.
		    params (Dict[str, Any]): Request parameter dictionary; an empty dictionary is used for
		        dataset retrieval.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			throw_if( 'params', params )

			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			self.endpoint = self.validate_endpoint( endpoint )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { }
			
			
			for key, value in params.items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, (dict, list) ):
				raise ValueError( 'The National Map returned an invalid JSON payload.' )
			if isinstance( self.payload, dict ) and (self.payload.get( 'error' ) or self.payload.get( 'errors' )):
				raise ValueError( 'The National Map returned an API error.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'request( self, endpoint: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_datasets( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve TNMAccess dataset metadata.

		Purpose:
		    Request the datasets endpoint, extract records, shape dataset rows, and package the
		    result.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'datasets'
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='datasets', params={ }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_dataset_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'fetch_datasets( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_products( self, dataset: str='', q: str='', bbox: str='', prod_formats: str='',
			max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Search TNMAccess products.

		Purpose:
		    Validate geographic bounds and pagination, attach optional dataset, search and format
		    filters, retrieve products, and shape metadata rows.

		Args:
		    dataset (str): Optional dataset filter. Defaults to an empty string.
		    q (str): Optional search expression. Defaults to an empty string.
		    bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
		        -180 through 180 and latitude within -90 through 90, with strictly increasing
		        bounds. Defaults to an empty string.
		    prod_formats (str): Optional product format filter. Defaults to an empty string.
		    max_items (int): Requested maximum record count from 1 through 500. Defaults to 25.
		    offset (int): Pagination offset from 0 through 10000. Defaults to 0.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'products'
			self.dataset = dataset
			self.query_text = q
			self.bbox = self.validate_bbox( bbox )
			self.prod_formats = prod_formats
			self.max_items = self.validate_max_items( max_items )
			self.offset = self.validate_offset( offset )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='products', params={ 'datasets': self.dataset,
					'q': self.query_text, 'bbox': self.bbox, 'prodFormats': self.prod_formats,
					'max': self.max_items, 'offset': self.offset }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_product_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = "fetch_products( self, dataset: str='', q: str='', bbox: str='', prod_formats: str = '', max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='products', dataset: str='', q: str='', bbox: str='',
			prod_formats: str='', max_items: int=25, offset: int=0,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a TNMAccess operation.

		Purpose:
		    Select datasets or products retrieval and forward applicable search filters.

		Args:
		    mode (str): datasets or products. Defaults to 'products'.
		    dataset (str): Optional dataset filter. Defaults to an empty string.
		    q (str): Optional search expression. Defaults to an empty string.
		    bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
		        -180 through 180 and latitude within -90 through 90, with strictly increasing
		        bounds. Defaults to an empty string.
		    prod_formats (str): Optional product format filter. Defaults to an empty string.
		    max_items (int): Requested maximum record count from 1 through 500. Defaults to 25.
		    offset (int): Pagination offset from 0 through 10000. Defaults to 0.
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
			
			if self.mode == 'datasets':
				return self.fetch_datasets( time=time )
			
			if self.mode == 'products':
				return self.fetch_products( dataset=dataset, q=q, bbox=bbox,
					prod_formats=prod_formats, max_items=max_items, offset=offset, time=time )
			
			raise ValueError( "Unsupported TNMAccess mode. Use 'datasets' or 'products'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSTheNationalMap'
			exception.method = "fetch( self, mode: str='products', dataset: str='', q: str='', bbox: str='', prod_formats: str='', max_items: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'USGSTheNationalMap'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
