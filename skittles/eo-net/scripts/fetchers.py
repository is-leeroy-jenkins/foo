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

class EoNet( Fetcher ):
	"""NASA EONET natural-event and category adapter.

	Purpose:
	    Retrieve NASA EONET v3 event and category records using optional source, category,
	    status, date and bounding-box filters, then shape and summarize records.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    source (Optional[str]): Requested event source filter.
	    category (Optional[str]): Requested event category filter.
	    status (Optional[str]): Requested normalized event status.
	    limit (Optional[int]): Requested event limit.
	    days (Optional[int]): Requested lookback period in days.
	    start_date (Optional[str]): Optional event start date.
	    end_date (Optional[str]): Optional event end date.
	    bbox (Optional[str]): Normalized bounding-box string in EONET coordinate order.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded EONET JSON object.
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
	source: Optional[ str ]
	category: Optional[ str ]
	status: Optional[ str ]
	limit: Optional[ int ]
	days: Optional[ int ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	bbox: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the EONET v3 base URL, events mode, open status, default limit of 25,
		    thirty-day lookback, JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://eonet.gsfc.nasa.gov/api/v3'
		self.mode = 'events'
		self.endpoint = None
		self.source = ''
		self.category = ''
		self.status = 'open'
		self.limit = 25
		self.days = 30
		self.start_date = ''
		self.end_date = ''
		self.bbox = ''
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
		return [ 'base_url', 'mode', 'endpoint', 'source', 'category', 'status', 'limit', 'days',
				'start_date', 'end_date', 'bbox', 'params', 'payload', 'result', 'response', 'url',
				'timeout', 'agents', 'headers', 'validate_endpoint', 'validate_status',
				'validate_limit', 'validate_days', 'validate_bbox', 'validate_date_pair',
				'shape_event_rows', 'shape_category_rows', 'summarize_rows', 'package_response',
				'request', 'fetch_events', 'fetch_categories', 'fetch', 'create_schema' ]
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate an EONET endpoint.

		Purpose:
		    Trim and lowercase the endpoint, then accept only events or categories.

		Args:
		    endpoint (str): events or categories.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			
			value = endpoint.strip( ).lower( )
			allowed = { 'events', 'categories' }
			
			if value not in allowed:
				raise ValueError( "endpoint must be 'events' or 'categories'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_status( self, status: str ) -> str:
		"""Validate an event status.

		Purpose:
		    Trim and lowercase the status, then accept open, closed, or all.

		Args:
		    status (str): open, closed, or all; trimmed and converted to lowercase.

		Returns:
		    str: Normalized accepted status.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'status', status )
			
			value = status.strip( ).lower( )
			allowed = { 'open', 'closed', 'all' }
			
			if value not in allowed:
				raise ValueError( "status must be 'open', 'closed', or 'all'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'validate_status( self, status: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the event limit.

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
			exception.cause = 'EoNet'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_days( self, days: int ) -> int:
		"""Validate the event lookback period.

		Purpose:
		    Require an integer from 1 through 3650, excluding booleans.

		Args:
		    days (int): Integer lookback period from 1 through 3650; booleans are rejected.

		Returns:
		    int: Original accepted lookback period.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'days', days )
			
			value = days
			if type( value ) is not int or value < 1 or value > 3650:
				raise ValueError( 'days must be between 1 and 3650.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'validate_days( self, days: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_bbox( self, bbox: str ) -> str:
		"""Validate and serialize EONET bounding coordinates.

		Purpose:
		    Allow empty bounds; otherwise parse four finite values in EONET coordinate order,
		    enforce geographic ranges and strict axis ordering, and serialize the numeric values.

		Args:
		    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
		        longitude within -180 through 180 and latitude within -90 through 90, with strictly
		        increasing west-to-east and south-to-north bounds.

		Returns:
		    str: Comma-separated floating-point bounds in EONET order, or an empty string.

		Raises:
		    Error: Raised when bounding coordinates cannot be parsed or violate constraints.
		"""
		try:
			value = ( bbox or '' ).strip( )
			
			if not value:
				return ''
			
			parts = [ part.strip( ) for part in value.split( ',' ) ]
			
			if len( parts ) != 4:
				raise ValueError( 'bbox must use min_lon,max_lat,max_lon,min_lat format.' )
			
			numbers = [ float( part ) for part in parts ]
			if not all( math.isfinite( number ) for number in numbers ):
				raise ValueError( 'bbox coordinates must be finite.' )
			min_lon, max_lat, max_lon, min_lat = numbers
			
			if min_lon < -180.0 or min_lon > 180.0:
				raise ValueError( 'bbox min_lon must be between -180 and 180.' )
			
			if max_lon < -180.0 or max_lon > 180.0:
				raise ValueError( 'bbox max_lon must be between -180 and 180.' )
			
			if min_lat < -90.0 or min_lat > 90.0:
				raise ValueError( 'bbox min_lat must be between -90 and 90.' )
			
			if max_lat < -90.0 or max_lat > 90.0:
				raise ValueError( 'bbox max_lat must be between -90 and 90.' )
			
			if min_lon >= max_lon:
				raise ValueError( 'bbox min_lon must be less than max_lon.' )
			
			if min_lat >= max_lat:
				raise ValueError( 'bbox min_lat must be less than max_lat.' )
			
			return ','.join( [ str( number ) for number in numbers ] )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'validate_bbox( self, bbox: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_date_pair( self, start_date: str='', end_date: str='' ) -> Tuple[ str, str ]:
		"""Validate optional EONET date bounds.

		Purpose:
		    Trim both dates, require both or neither, parse nonempty dates using YYYY-MM-DD, and
		    reject reversed intervals.

		Args:
		    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
		        Defaults to an empty string.
		    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
		        Defaults to an empty string.

		Returns:
		    Tuple[str, str]: Trimmed start and end values, both empty when omitted.

		Raises:
		    Error: Raised when dates are incomplete, invalid, or reversed.
		"""
		try:
			start_value = ( start_date or '' ).strip( )
			end_value = ( end_date or '' ).strip( )
			
			if ( start_value != '' ) != ( end_value != '' ):
				raise ValueError( 'start_date and end_date must either both be supplied or both be '
				                  'blank.' )
			
			if start_value and end_value:
				try:
					start_time = dt.datetime.strptime( start_value, '%Y-%m-%d' )
					end_time = dt.datetime.strptime( end_value, '%Y-%m-%d' )
				except ValueError as exc:
					raise ValueError( 'EONET dates must use valid YYYY-MM-DD values.' ) from exc
				if start_time > end_time:
					raise ValueError( 'start_date must be on or before end_date.' )
			
			return start_value, end_value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = "validate_date_pair( self, start_date: str='', end_date: str='' ) -> Tuple[ str, str ]"
			Logger( ).write( exception )
			raise exception
	
	def shape_event_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape EONET natural-event records.

		Purpose:
		    Extract event metadata and derive status from the closed date. Use the last geometry
		    list entry and extract coordinates only for point geometry.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Event IDs, titles, status, closed dates, categories, sources,
		        geometry counts and metadata, point coordinates, links, and descriptions.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				categories = item.get( 'categories', [ ] ) or [ ]
				sources = item.get( 'sources', [ ] ) or [ ]
				geometry = item.get( 'geometry', [ ] ) or [ ]
				last_geometry = geometry[ -1 ] if isinstance( geometry, list ) and geometry else { }
				if not isinstance( last_geometry, dict ):
					last_geometry = { }
				coordinates = last_geometry.get( 'coordinates', [ ] ) or [ ]
				geometry_type = str( last_geometry.get( 'type', '' ) or '' )
				latitude = None
				longitude = None
				
				if geometry_type.lower( ) == 'point' and isinstance( coordinates, list ):
					longitude = coordinates[ 0 ] if len( coordinates ) > 0 else None
					latitude = coordinates[ 1 ] if len( coordinates ) > 1 else None
				
				category_titles = ', '.join( [
						str( category.get( 'title', category.get( 'id', '' ) ) ) for category in
						categories if isinstance( category, dict ) ] )
				source_ids = ', '.join( [ str( source.get( 'id', source.get( 'title', '' ) ) ) for
						source in sources if isinstance( source, dict ) ] )
				closed_date = str( item.get( 'closed', '' ) or '' )
				status = 'closed' if closed_date else 'open'
				
				rows.append( { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
						'Status': status, 'Closed Date': closed_date, 'Categories':
							category_titles,
						'Sources': source_ids, 'Geometry Count': len( geometry ) if isinstance( geometry, list ) else 0,
						'Last Geometry Type': geometry_type,
						'Last Geometry Date': last_geometry.get( 'date', '' ), 'Latitude':
							latitude,
						'Longitude': longitude, 'Link': item.get( 'link', '' ),
						'Description': item.get( 'description', '' ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'shape_event_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_category_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape EONET category records.

		Purpose:
		    Extract category identifier, title, description, and link.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented category metadata rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
						'Description': item.get( 'description', '' ),
						'Link': item.get( 'link', '' ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'shape_category_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped EONET records.

		Purpose:
		    Count rows, count rows with open status, and retain the first title and categories.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, open_count, first_title, and first_categories.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			open_count = 0
			first_title = ''
			first_categories = ''
			
			for row in rows or [ ]:
				if str( row.get( 'Status', '' ) ).lower( ) == 'open':
					open_count += 1
			
			if rows:
				first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
				first_categories = str( rows[ 0 ].get( 'Categories', '' ) or '' )
			
			return { 'count': count, 'open_count': open_count, 'first_title': first_title,
					'first_categories': first_categories }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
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
			exception.cause = 'EoNet'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an EONET API request.

		Purpose:
		    Validate endpoint, optional parameter dictionary and positive integer timeout; omit None
		    and blank strings, issue a GET request, reject provider errors, and require the
		    endpoint-specific list of dictionaries.

		Args:
		    endpoint (str): events or categories.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			self.endpoint = self.validate_endpoint( endpoint )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { }
			
			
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
				raise ValueError( 'EONET returned an invalid JSON object.' )
			if self.payload.get( 'error' ) or self.payload.get( 'errors' ):
				raise ValueError( 'EONET reported a provider error.' )
			record_key = 'events' if self.endpoint == 'events' else 'categories'
			if not isinstance( self.payload.get( record_key ), list ) or any( not isinstance( item, dict ) for item in self.payload[ record_key ] ):
				raise ValueError( 'EONET returned an invalid record collection.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_events( self, source: str='', category: str='', status: str='open', limit: int=25,
			days: int=30, start_date: str='', end_date: str='', bbox: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve EONET natural events.

		Purpose:
		    Validate status, integer limit and lookback, optional date pair and bounding box, submit
		    event filters including days even when explicit dates are supplied, and package shaped
		    events.

		Args:
		    source (str): Optional event source filter. Defaults to an empty string.
		    category (str): Optional event category filter. Defaults to an empty string.
		    status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
		        'open'.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.
		    days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
		        to 30.
		    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
		        Defaults to an empty string.
		    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
		        Defaults to an empty string.
		    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
		        longitude within -180 through 180 and latitude within -90 through 90, with strictly
		        increasing west-to-east and south-to-north bounds. Defaults to an empty string.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'status', status )
			throw_if( 'limit', limit )
			throw_if( 'days', days )

			
			self.mode = 'events'
			self.source = ( source or '' ).strip( )
			self.category = ( category or '' ).strip( )
			self.status = self.validate_status( status )
			self.limit = self.validate_limit( limit )
			self.days = self.validate_days( days )
			self.start_date, self.end_date = self.validate_date_pair( start_date=start_date,
				end_date=end_date )
			self.bbox = self.validate_bbox( bbox )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='events', params={ 'source': self.source,
					'category': self.category, 'status': self.status, 'limit': self.limit,
					'days': self.days, 'start': self.start_date, 'end': self.end_date,
					'bbox': self.bbox }, time=self.timeout )
			
			records = (
					self.payload.get( 'events', [ ] ) if isinstance( self.payload, dict ) else [ ])
			rows = self.shape_event_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = "fetch_events( self, source: str='', category: str='', status: str='open', limit: int = 25, days: int=30, start_date: str='', end_date: str='', bbox: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_categories( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve EONET event categories.

		Purpose:
		    Request the categories endpoint without filters and package shaped category metadata.

		Args:
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'categories'
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='categories', params={ }, time=self.timeout )
			
			records = (
					self.payload.get( 'categories', [ ] ) if isinstance( self.payload, dict ) else
					[ ])
			rows = self.shape_category_rows( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = 'fetch_categories( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='events', source: str='', category: str='', status: str = 'open',
			limit: int=25, days: int=30, start_date: str='', end_date: str='', bbox: str = '',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an EONET retrieval operation.

		Purpose:
		    Normalize mode and select events or categories retrieval, forwarding applicable event
		    filters.

		Args:
		    mode (str): events or categories. Defaults to 'events'.
		    source (str): Optional event source filter. Defaults to an empty string.
		    category (str): Optional event category filter. Defaults to an empty string.
		    status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
		        'open'.
		    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
		        25.
		    days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
		        to 30.
		    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
		        Defaults to an empty string.
		    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
		        Defaults to an empty string.
		    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
		        longitude within -180 through 180 and latitude within -90 through 90, with strictly
		        increasing west-to-east and south-to-north bounds. Defaults to an empty string.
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
			
			self.mode = ( mode or 'events' ).strip( ).lower( )
			
			if self.mode == 'events':
				return self.fetch_events( source=source, category=category, status=status,
					limit=limit, days=days, start_date=start_date, end_date=end_date, bbox=bbox,
					time=time )
			
			if self.mode == 'categories':
				return self.fetch_categories( time=time )
			
			raise ValueError( "Unsupported EONET mode. Use 'events' or 'categories'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EoNet'
			exception.method = "fetch( self, mode: str='events', source: str='', category: str='', status: str = 'open', limit: int=25, days: int=30, start_date: str='', end_date: str='', bbox: str = '', time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'EoNet'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
