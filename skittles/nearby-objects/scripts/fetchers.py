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
import re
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

class NearbyObjects( Fetcher ):
	"""NASA JPL small-body and fireball data adapter.

	Purpose:
	    Retrieve close approaches, small-body object details, human-accessible target summaries
	    and individual objects, and fireball observations through JPL SSD endpoints.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    base_url (Optional[str]): Base provider API URL.
	    url (Optional[str]): Latest endpoint or request URL.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    mode (Optional[str]): Selected retrieval operation.
	    start_date (Optional[str]): Start date of the requested interval.
	    end_date (Optional[str]): End date of the requested interval.
	    query (Optional[str]): Latest search value.
	    dist_max (Optional[str]): Maximum close-approach distance with unit suffix.
	    body (Optional[str]): Close-approach target body.
	    sort (Optional[str]): Close-approach sort expression.
	    limit (Optional[int]): Requested record count.
	    agents (Optional[str]): Configured HTTP user-agent.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Any): Latest decoded SSD JSON object.
	    dv (float): NHATS delta-v threshold.
	    dur (int): NHATS mission duration in days.
	    stay (int): NHATS stay duration in days.
	    launch (str): NHATS launch window.
	    start (dt.date): Parsed close-approach start date.
	    end (dt.date): Parsed close-approach end date.
	    result (Optional[Dict[str, Any]]): Latest packaged SSD response.
	    query_type (str): Small-body search selector.
	    include_physical (bool): Whether physical parameters are requested.
	    include_close_approaches (bool): Whether close-approach details are requested.
	    include_discovery (bool): Whether discovery details are requested.
	    ca_body (str): Body filter for object close-approach details.
	    h (float): NHATS absolute magnitude threshold.
	    occ (int): NHATS orbit condition code.
	"""
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	query: Optional[ str ]
	dist_max: Optional[ str ]
	body: Optional[ str ]
	sort: Optional[ str ]
	limit: Optional[ int ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider configuration.

		Purpose:
		    Configure the JPL SSD base URL, request headers, Earth close-approach defaults, and
		    empty query state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.base_url = 'https://ssd-api.jpl.nasa.gov'
		self.url = None
		self.params = { }
		self.mode = 'close_approaches'
		self.start_date = ''
		self.end_date = ''
		self.query = ''
		self.dist_max = '10LD'
		self.body = 'Earth'
		self.sort = 'date'
		self.limit = 20
		self.agents = cfg.AGENTS
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'url', 'params', 'mode', 'start_date', 'end_date', 'query',
				'dist_max',
				'body', 'sort', 'limit', 'fetch_close_approaches', 'fetch_object_lookup',
				'request', 'validate_nhats_options', 'fetch_nhats_summary', 'fetch_nhats_object', 'fetch_fireballs', 'fetch',
				'create_schema' ]
	
	def request( self, time: int=20 ) -> Dict[ str, Any ]:
		"""Execute the configured endpoint request.

		Purpose:
		    Send an HTTP GET using the retained URL, parameters, and headers, check HTTP status,
		    decode JSON, and reject provider error responses.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Decoded provider JSON object.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'time', time )
			self.timeout = time
			self.response = requests.get( url=self.url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'JPL SSD response must be a JSON object.' )
			if self.payload.get( 'error' ):
				raise ValueError( f"JPL SSD API error: {self.payload[ 'error' ]}" )
			return self.payload
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = 'request( self, time: int=20 ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception

	def validate_nhats_options( self, dv: float, dur: int, stay: int, launch: str ) -> None:
		"""Validate NHATS mission filters.

		Purpose:
		    Store the supplied mission filters and check allowed delta-v, duration, stay, and
		    launch-window values.

		Args:
		    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
		    dur (int): Mission duration in days, 60 through 450 in 30-day increments.
		    stay (int): Stay duration in days: 8, 16, 24, or 32.
		    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
		        2020-2045.

		Returns:
		    None: Stores validated mission filter state; no value is returned.

		Raises:
		    Error: Raised when required mission filters are missing or outside the accepted values.
		"""
		try:
			throw_if( 'dv', dv )
			throw_if( 'dur', dur )
			throw_if( 'stay', stay )
			throw_if( 'launch', launch )
			self.dv = dv
			self.dur = dur
			self.stay = stay
			self.launch = launch
			if self.dv not in range( 4, 13 ):
				raise ValueError( 'NHATS dv must be an integer from 4 through 12.' )
			if self.dur not in range( 60, 451, 30 ):
				raise ValueError( 'NHATS dur must be between 60 and 450 in 30-day steps.' )
			if self.stay not in (8, 16, 24, 32):
				raise ValueError( 'NHATS stay must be 8, 16, 24, or 32 days.' )
			if self.launch not in ('2020-2025', '2025-2030', '2030-2035',
					'2035-2040', '2040-2045', '2020-2045'):
				raise ValueError( 'Unsupported NHATS launch window.' )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = 'validate_nhats_options( self, dv: float, dur: int, stay: int, launch: str ) -> None'
			Logger( ).write( exception )
			raise exception


	def fetch_close_approaches( self, start_date: str, end_date: str, dist_max: str='10LD',
			body: str='Earth', sort: str='date', limit: int=20, time: int=20 ) -> Dict[ str, Any ]:
		"""Retrieve small-body close approaches.

		Purpose:
		    Validate dates, record limit, distance expression and sort field, then query cad.api and
		    package its tabular response.

		Args:
		    start_date (str): Start date parsed as YYYY-MM-DD.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
		    dist_max (str): Maximum distance with numeric magnitude and LD, au, AU, km, or KM
		        suffix. Defaults to '10LD'.
		    body (str): Close-approach body filter. Defaults to 'Earth'.
		    sort (str): date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests
		        descending order. Defaults to 'date'.
		    limit (int): Positive requested record count. Defaults to 20.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'limit', limit )

			throw_if( 'start_date', start_date )
			throw_if( 'end_date', end_date )
			self.mode = 'close_approaches'
			self.start_date = start_date
			self.end_date = end_date
			self.dist_max = dist_max
			self.body = body
			self.sort = sort
			self.limit = limit
			self.start = dt.datetime.strptime( self.start_date, '%Y-%m-%d' ).date( )
			self.end = dt.datetime.strptime( self.end_date, '%Y-%m-%d' ).date( )
			if self.start > self.end:
				raise ValueError( 'start_date must be on or before end_date.' )
			if self.limit < 1:
				raise ValueError( 'limit must be positive.' )
			if self.sort.lstrip( '-' ) not in ('date', 'dist', 'dist-min',
					'v-inf', 'v-rel', 'h', 'object'):
				raise ValueError( 'Unsupported JPL CAD sort field.' )
			if not re.fullmatch( r'[0-9]+(?:\.[0-9]+)?(?:LD|au|AU|km|KM)',
					self.dist_max ):
				raise ValueError( 'dist_max must contain a supported distance unit.' )
			self.url = f'{self.base_url}/cad.api'
			self.params = { 'date-min': self.start_date, 'date-max': self.end_date,
				'dist-max': self.dist_max, 'body': self.body, 'sort': self.sort,
				'limit': self.limit }
			payload = self.request( time=time )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'count': payload.get( 'count', 0 ), 'fields': payload.get( 'fields', [ ] ),
				'data': payload.get( 'data', [ ] ), 'signature': payload.get( 'signature', { } ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch_close_approaches( self, start_date: str, end_date: str, dist_max: str='10LD', body: str='Earth', sort: str='date', limit: int=20, time: int=20 ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception
	
	def fetch_object_lookup( self, query: str, query_type: str='sstr',
			include_physical: bool = True, include_close_approaches: bool=True,
			ca_body: str='Earth', include_discovery: bool = True,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve small-body object details.

		Purpose:
		    Validate the search selector, assemble optional physical, close-approach and discovery
		    flags, and query sbdb.api.

		Args:
		    query (str): Nonblank object search value.
		    query_type (str): Search selector: sstr, spk, or des. Defaults to 'sstr'.
		    include_physical (bool): Include physical parameters. Defaults to True.
		    include_close_approaches (bool): Include close-approach data. Defaults to True.
		    ca_body (str): Body filter for included close approaches. Defaults to 'Earth'.
		    include_discovery (bool): Include discovery data. Defaults to True.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'include_physical', include_physical )

			throw_if( 'include_close_approaches', include_close_approaches )

			throw_if( 'include_discovery', include_discovery )

			throw_if( 'query', query )
			self.mode = 'object_lookup'
			self.query = query
			throw_if( 'query_type', query_type )
			self.query_type = query_type
			if self.query_type not in ('sstr', 'spk', 'des'):
				raise ValueError( 'query_type must be sstr, spk, or des.' )
			self.include_physical = include_physical
			self.include_close_approaches = include_close_approaches
			self.include_discovery = include_discovery
			self.ca_body = ca_body
			self.url = f'{self.base_url}/sbdb.api'
			self.params = { self.query_type: self.query,
				'phys-par': '1' if self.include_physical else '0',
				'ca-data': '1' if self.include_close_approaches else '0',
				'discovery': '1' if self.include_discovery else '0' }
			if self.include_close_approaches and self.ca_body:
				self.params[ 'ca-body' ] = self.ca_body
			payload = self.request( time=time )
			self.result = { 'mode': self.mode, 'url': self.url,
				'params': self.params, 'data': payload }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch_object_lookup( self, query: str, query_type: str='sstr', include_physical: bool = True, include_close_approaches: bool=True, ca_body: str='Earth', include_discovery: bool = True, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_nhats_summary( self, dv: float=6.0, dur: int=360, stay: int=8,
			launch: str = '2020-2045', h: float=26.0, occ: int=7,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve human-accessible target summaries.

		Purpose:
		    Validate mission and magnitude filters and orbit condition code, then request NHATS
		    summary data.

		Args:
		    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
		        Defaults to 6.0.
		    dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
		        360.
		    stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
		    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
		        2020-2045. Defaults to '2020-2045'.
		    h (float): Absolute magnitude threshold; accepted whole-number values 16 through 30.
		        Defaults to 26.0.
		    occ (int): Orbit condition code from 0 through 8. Defaults to 7.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			self.validate_nhats_options( dv=dv, dur=dur, stay=stay, launch=launch )
			self.h = h
			self.occ = occ
			if self.h not in range( 16, 31 ):
				raise ValueError( 'NHATS h must be an integer from 16 through 30.' )
			if self.occ not in range( 9 ):
				raise ValueError( 'NHATS occ must be between 0 and 8.' )
			self.mode = 'nhats_summary'
			self.url = f'{self.base_url}/nhats.api'
			self.params = { 'dv': self.dv, 'dur': self.dur, 'stay': self.stay,
				'launch': self.launch, 'h': self.h, 'occ': self.occ }
			payload = self.request( time=time )
			self.result = { 'mode': self.mode, 'url': self.url,
				'params': self.params, 'data': payload }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch_nhats_summary( self, dv: float=6.0, dur: int=360, stay: int=8, launch: str = '2020-2045', h: float=26.0, occ: int=7, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_nhats_object( self, designation: str, dv: float=6.0, dur: int=360,
			stay: int = 8, launch: str='2020-2045', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve accessibility data for a designated object.

		Purpose:
		    Validate the object designation and mission filters and request individual NHATS data.

		Args:
		    designation (str): Nonblank small-body designation.
		    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
		        Defaults to 6.0.
		    dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
		        360.
		    stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
		    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
		        2020-2045. Defaults to '2020-2045'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'designation', designation )
			self.validate_nhats_options( dv=dv, dur=dur, stay=stay, launch=launch )
			self.mode = 'nhats_object'
			self.query = designation
			self.url = f'{self.base_url}/nhats.api'
			self.params = { 'des': self.query, 'dv': self.dv, 'dur': self.dur,
				'stay': self.stay, 'launch': self.launch }
			payload = self.request( time=time )
			self.result = { 'mode': self.mode, 'url': self.url,
				'params': self.params, 'data': payload }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch_nhats_object( self, designation: str, dv: float=6.0, dur: int=360, stay: int = 8, launch: str='2020-2045', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_fireballs( self, date_min: str='', limit: int=20,
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve fireball observations.

		Purpose:
		    Validate the record limit and optional minimum date, then query fireball.api and package
		    its tabular response.

		Args:
		    date_min (str): Optional earliest date parsed as YYYY-MM-DD. Defaults to an empty
		        string.
		    limit (int): Positive requested record count. Defaults to 20.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'limit', limit )

			self.limit = limit
			if self.limit < 1:
				raise ValueError( 'limit must be positive.' )
			self.start_date = date_min
			if self.start_date:
				dt.datetime.strptime( self.start_date, '%Y-%m-%d' )
			self.mode = 'fireballs'
			self.url = f'{self.base_url}/fireball.api'
			self.params = { 'limit': self.limit }
			if self.start_date:
				self.params[ 'date-min' ] = self.start_date
			payload = self.request( time=time )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'count': payload.get( 'count', 0 ), 'fields': payload.get( 'fields', [ ] ),
				'data': payload.get( 'data', [ ] ), 'signature': payload.get( 'signature', { } ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch_fireballs( self, date_min: str='', limit: int=20, time: int=20 ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='close_approaches', start_date: str='', end_date: str='',
			query: str='', query_type: str='sstr', dist_max: str='10LD', body: str='Earth',
			sort: str='date', limit: int=20, dv: float=6.0, dur: int=360, stay: int=8,
			launch: str='2020-2045', h: float=26.0, occ: int=7,
			include_physical: bool=True, include_close_approaches: bool=True, ca_body: str='Earth',
			include_discovery: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a JPL SSD retrieval operation.

		Purpose:
		    Select close approaches, object lookup, NHATS summary, NHATS object, or fireball
		    retrieval and forward the corresponding filters.

		Args:
		    mode (str): close_approaches, object_lookup, nhats_summary, nhats_object, or fireballs.
		        Defaults to 'close_approaches'.
		    start_date (str): Start date parsed as YYYY-MM-DD. Defaults to an empty string; required
		        for close approaches and optional for fireballs.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
		        empty string; required for close approaches.
		    query (str): Object search value or NHATS designation. Defaults to an empty string.
		    query_type (str): Search selector: sstr, spk, or des. Defaults to 'sstr'.
		    dist_max (str): Maximum distance with numeric magnitude and LD, au, AU, km, or KM
		        suffix. Defaults to '10LD'.
		    body (str): Close-approach body filter. Defaults to 'Earth'.
		    sort (str): date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests
		        descending order. Defaults to 'date'.
		    limit (int): Positive requested record count. Defaults to 20.
		    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
		        Defaults to 6.0.
		    dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
		        360.
		    stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
		    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
		        2020-2045. Defaults to '2020-2045'.
		    h (float): Absolute magnitude threshold; accepted whole-number values 16 through 30.
		        Defaults to 26.0.
		    occ (int): Orbit condition code from 0 through 8. Defaults to 7.
		    include_physical (bool): Include physical parameters. Defaults to True.
		    include_close_approaches (bool): Include close-approach data. Defaults to True.
		    ca_body (str): Body filter for included close approaches. Defaults to 'Earth'.
		    include_discovery (bool): Include discovery data. Defaults to True.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Packaged response for the selected SSD operation.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			
			if self.mode == 'close_approaches':
				return self.fetch_close_approaches( start_date=start_date, end_date=end_date,
					dist_max=dist_max, body=body, sort=sort, limit=limit, time=time )
			
			if self.mode == 'object_lookup':
				return self.fetch_object_lookup( query=query, query_type=query_type,
					include_physical=include_physical,
					include_close_approaches=include_close_approaches, ca_body=ca_body,
					include_discovery=include_discovery, time=time )
			
			if self.mode == 'nhats_summary':
				return self.fetch_nhats_summary( dv=dv, dur=dur, stay=stay, launch=launch, h=h,
					occ=occ, time=time )
			
			if self.mode == 'nhats_object':
				return self.fetch_nhats_object( designation=query, dv=dv, dur=dur, stay=stay,
					launch=launch, time=time )
			
			if self.mode == 'fireballs':
				return self.fetch_fireballs( date_min=start_date, limit=limit, time=time )
			
			raise ValueError( "Unsupported mode." )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = "fetch( self, mode: str='close_approaches', start_date: str='', end_date: str='', query: str='', query_type: str='sstr', dist_max: str='10LD', body: str = 'Earth', sort: str='date', limit: int=20, dv: float=6.0, dur: int=360, stay: int=8, launch: str='2020-2045', h: float=26.0, occ: int=7, include_physical: bool=True, include_close_approaches: bool=True, ca_body: str = 'Earth', include_discovery: bool=True, time: int=20 ) -> Dict[ str, Any ] | None"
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
					'description': f'{description.strip( )} This function uses the '
					               f'{tool.strip( )} '
					               f'service.',
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NearbyObjects'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
