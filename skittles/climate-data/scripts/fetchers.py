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

import datetime as dt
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

class ClimateData( Fetcher ):
	"""NOAA NCEI Access Services climate retrieval adapter.

	Purpose:
	    Search NCEI datasets and retrieve climate data through separate search and data
	    endpoints, validate time intervals and pagination, and shape decoded records.

	Attributes:
	    data_url (Optional[str]): NCEI Access Data Service endpoint.
	    search_url (Optional[str]): NCEI Access Search Service base URL.
	    mode (Optional[str]): Selected retrieval operation.
	    keyword (Optional[str]): Dataset search keyword.
	    dataset (Optional[str]): Requested climate dataset identifier.
	    start_date (Optional[str]): Latest lower date or datetime bound.
	    end_date (Optional[str]): Latest upper date or datetime bound.
	    stations (Optional[str]): Requested station selection.
	    data_types (Optional[str]): Requested data-type selection.
	    limit (Optional[int]): Requested record limit.
	    offset (Optional[int]): Requested dataset-search offset.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded JSON object or list.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	data_url: Optional[ str ]
	search_url: Optional[ str ]
	mode: Optional[ str ]
	keyword: Optional[ str ]
	dataset: Optional[ str ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	stations: Optional[ str ]
	data_types: Optional[ str ]
	limit: Optional[ int ]
	offset: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure NCEI search and data URLs, datasets mode, default limit of 25, zero offset,
		    JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.data_url = 'https://www.ncei.noaa.gov/access/services/data/v1'
		self.search_url = 'https://www.ncei.noaa.gov/access/services/search/v1'
		self.mode = 'datasets'
		self.keyword = ''
		self.dataset = ''
		self.start_date = ''
		self.end_date = ''
		self.stations = ''
		self.data_types = ''
		self.limit = 25
		self.offset = 0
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
		return [ 'data_url', 'search_url', 'mode', 'keyword', 'dataset', 'start_date', 'end_date',
				'stations', 'data_types', 'limit', 'offset', 'params', 'payload', 'result',
				'response', 'url', 'timeout', 'agents', 'headers', 'validate_limit',
				'validate_offset', 'validate_date_range', 'coalesce_records', 'shape_dataset_rows',
				'shape_data_rows', 'summarize_rows', 'package_response', 'request',
				'fetch_datasets', 'fetch_data', 'fetch', 'create_schema' ]
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the record limit.

		Purpose:
		    Require an integer from 1 through 500, excluding booleans.

		Args:
		    limit (int): Integer record limit from 1 through 500; booleans are rejected.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'limit', limit )

			if type( limit ) is not int or limit < 1 or limit > 500:
				raise ValueError( 'limit must be between 1 and 500.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_offset( self, offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Require an integer from 0 through 10000, excluding booleans.

		Args:
		    offset (int): Integer offset from 0 through 10000; booleans are rejected.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'offset', offset )

			if type( offset ) is not int or offset < 0 or offset > 10000:
				raise ValueError( 'offset must be between 0 and 10000.' )
			
			return offset
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'validate_offset( self, offset: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_date_range( self, start_date: str, end_date: str ) -> Tuple[ str, str ]:
		"""Validate a climate observation date range.

		Purpose:
		    Trim both values, parse ISO 8601 dates or datetimes with Z/z interpreted as UTC, reject
		    mixed timezone-aware and naive values, and require a nondecreasing interval.

		Args:
		    start_date (str): ISO 8601 start date or datetime.
		    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
		        supplied; both must consistently include or omit timezone information.

		Returns:
		    Tuple[str, str]: Trimmed original start and end date strings.

		Raises:
		    Error: Raised when dates are missing, invalid, incompatible, or reversed.
		"""
		try:
			throw_if( 'start_date', start_date )
			throw_if( 'end_date', end_date )
			start_value = start_date.strip( )
			end_value = end_date.strip( )
			try:
				start_time = dt.datetime.fromisoformat( start_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
				end_time = dt.datetime.fromisoformat( end_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
			except ValueError as exc:
				raise ValueError( 'Dates must be valid ISO 8601 values.' ) from exc
			if (start_time.tzinfo is None) != (end_time.tzinfo is None):
				raise ValueError( 'Both dates must use compatible time zones.' )
			if start_time > end_time:
				raise ValueError( 'start_date must be on or before end_date.' )
			
			return start_value, end_value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'validate_date_range( self, start_date: str, end_date: str ) -> Tuple[ str, str ]'
			Logger( ).write( exception )
			raise exception
	
	def coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under results, data, items,
		    or records in a dictionary payload, or wrap a standalone dictionary. Return an empty
		    list for other payloads.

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
			
			for key in [ 'results', 'data', 'items', 'records' ]:
				value = payload.get( key, None )
				
				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]
			
			return [ payload ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_dataset_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape climate dataset metadata.

		Purpose:
		    Extract identifier, dataset, title, description, and date bounds using alternate
		    provider field names.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented climate dataset rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ),
						'Dataset': (item.get( 'dataset', None ) or item.get( 'name', '' )),
						'Title': (item.get( 'title', None ) or item.get( 'name', '' )),
						'Description': (
								item.get( 'description', None ) or item.get( 'summary', '' )),
						'Start Date': item.get( 'startDate', '' ),
						'End Date': item.get( 'endDate', '' ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'shape_dataset_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_data_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape climate data records.

		Purpose:
		    Replace underscores in each field name with spaces, apply title case, and preserve the
		    associated values.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Climate data dictionaries with display-oriented field names.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			for item in records or [ ]:
				row: Dict[ str, Any ] = { }
				
				for key, value in item.items( ):
					friendly_key = str( key ).replace( '_', ' ' ).title( )
					row[ friendly_key ] = value
				
				rows.append( row )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'shape_data_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped climate records.

		Purpose:
		    Count rows and derive the first title and dataset from the first row's available
		    metadata fields.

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
					rows[ 0 ].get( 'Title', '' ) or rows[ 0 ].get( 'Station', '' ) or rows[
						0 ].get( 'Date', '' ) or rows[ 0 ].get( 'Start Date', '' ) or '' )
				first_dataset = str(
					rows[ 0 ].get( 'Dataset', '' ) or rows[ 0 ].get( 'Datatype', '' ) or rows[
						0 ].get( 'Data Type', '' ) or '' )
			
			return { 'count': count, 'first_title': first_title, 'first_dataset': first_dataset }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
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
			exception.cause = 'ClimateData'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an NCEI Access Services request.

		Purpose:
		    Validate URL, parameter dictionary and positive integer timeout, omit None and blank
		    strings, issue a GET request, require a JSON list or object, and reject provider error
		    fields.

		Args:
		    url (str): Nonblank request URL.
		    params (Dict[str, Any]): Request parameter dictionary.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )
			throw_if( 'params', params )

			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			self.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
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
			content_type = str( self.response.headers.get( 'Content-Type', '' ) ).lower( )
			if 'application/json' in content_type or '+json' in content_type:
				self.payload = self.response.json( )
			else:
				self.payload = self.response.text or ''
			if not isinstance( self.payload, (dict, list) ):
				raise ValueError( 'NOAA returned a non-JSON response.' )
			if isinstance( self.payload, dict ) and any( self.payload.get( key ) for key in ('error', 'errors', 'errorMessage', 'errorCode') ):
				raise ValueError( 'NOAA reported a provider error.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = 'request( self, url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_datasets( self, keyword: str='', start_date: str='', end_date: str='',
			limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Search NCEI climate datasets.

		Purpose:
		    Validate integer paging and optional ISO date filters, query the datasets search path
		    with keyword and date parameters, and package shaped metadata.

		Args:
		    keyword (str): Optional dataset-search keyword. Defaults to an empty string.
		    start_date (str): ISO 8601 start date or datetime. Defaults to an empty string.
		    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
		        supplied; both must consistently include or omit timezone information. Defaults to
		        an empty string.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.
		    offset (int): Integer offset from 0 through 10000; booleans are rejected. Defaults to 0.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'limit', limit )
			throw_if( 'offset', offset )

			
			self.mode = 'datasets'
			self.keyword = ( keyword or '' ).strip( )
			self.start_date = ( start_date or '' ).strip( )
			self.end_date = ( end_date or '' ).strip( )
			self.limit = self.validate_limit( limit )
			self.offset = self.validate_offset( offset )
			throw_if( 'time', time )
			self.timeout = time
			if self.start_date and self.end_date:
				self.start_date, self.end_date = self.validate_date_range( self.start_date,
					self.end_date )
			else:
				for date_value in (self.start_date, self.end_date):
					if date_value:
						try:
							dt.datetime.fromisoformat( date_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
						except ValueError as exc:
							raise ValueError( 'Dates must be valid ISO 8601 values.' ) from exc
			
			self.request( url=f'{self.search_url}/datasets', params={ 'keyword': self.keyword,
					'startDate': self.start_date, 'endDate': self.end_date, 'limit': self.limit,
					'offset': self.offset }, time=self.timeout )
			records = self.coalesce_records( self.payload )
			rows = self.shape_dataset_rows( records )
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = "fetch_datasets( self, keyword: str='', start_date: str='', end_date: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_data( self, dataset: str, start_date: str, end_date: str, stations: str='',
			data_types: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve NCEI climate observations.

		Purpose:
		    Validate dataset and required date range, attach optional station and data-type
		    selectors and limit, request JSON, and package shaped data.

		Args:
		    dataset (str): Nonblank dataset identifier.
		    start_date (str): ISO 8601 start date or datetime.
		    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
		        supplied; both must consistently include or omit timezone information.
		    stations (str): Optional provider station selection. Defaults to an empty string.
		    data_types (str): Optional provider data-type selection. Defaults to an empty string.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'dataset', dataset )
			throw_if( 'start_date', start_date )
			throw_if( 'end_date', end_date )
			throw_if( 'limit', limit )

			
			self.mode = 'data'
			self.dataset = dataset.strip( )
			self.start_date, self.end_date = self.validate_date_range( start_date, end_date )
			self.stations = ( stations or '' ).strip( )
			self.data_types = ( data_types or '' ).strip( )
			self.limit = self.validate_limit( limit )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( url=self.data_url, params={ 'dataset': self.dataset,
					'startDate': self.start_date, 'endDate': self.end_date,
					'stations': self.stations, 'dataTypes': self.data_types, 'format': 'json',
					'limit': self.limit }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_data_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = "fetch_data( self, dataset: str, start_date: str, end_date: str, stations: str='', data_types: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='datasets', keyword: str='', dataset: str='', start_date: str='',
			end_date: str='', stations: str='', data_types: str='', limit: int=25, offset: int=0,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an NCEI retrieval operation.

		Purpose:
		    Normalize mode and select datasets search or data retrieval; offset applies only to
		    dataset search.

		Args:
		    mode (str): datasets or data. Defaults to 'datasets'.
		    keyword (str): Optional dataset-search keyword. Defaults to an empty string.
		    dataset (str): Nonblank dataset identifier. Defaults to an empty string; required in
		        data mode.
		    start_date (str): ISO 8601 start date or datetime. Defaults to an empty string. Required
		        in data mode.
		    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
		        supplied; both must consistently include or omit timezone information. Defaults to
		        an empty string. Required in data mode.
		    stations (str): Optional provider station selection. Defaults to an empty string.
		    data_types (str): Optional provider data-type selection. Defaults to an empty string.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.
		    offset (int): Integer offset from 0 through 10000; booleans are rejected. Defaults to 0.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = ( mode or 'datasets' ).strip( ).lower( )
			
			if self.mode == 'datasets':
				return self.fetch_datasets( keyword=keyword, start_date=start_date,
					end_date=end_date, limit=limit, offset=offset, time=time )
			
			if self.mode == 'data':
				return self.fetch_data( dataset=dataset, start_date=start_date, end_date=end_date,
					stations=stations, data_types=data_types, limit=limit, time=time )
			
			raise ValueError( "Unsupported ClimateData mode. Use 'datasets' or 'data'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ClimateData'
			exception.method = "fetch( self, mode: str='datasets', keyword: str='', dataset: str='', start_date: str = '', end_date: str='', stations: str='', data_types: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'ClimateData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
