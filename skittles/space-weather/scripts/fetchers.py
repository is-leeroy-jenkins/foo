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

class SpaceWeather( Fetcher ):
	"""NASA DONKI space-weather retrieval adapter.

	Purpose:
	    Map supported space-weather operations to DONKI endpoints, apply endpoint-specific
	    filters, and package decoded event or notification data without exposing the API key in
	    returned parameters.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    base_url (Optional[str]): Base provider API URL.
	    api_key (Optional[str]): Provider API key loaded from configuration.
	    url (Optional[str]): Latest endpoint or request URL.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    mode (Optional[str]): Selected retrieval operation.
	    start_date (Optional[str]): Start date of the requested interval.
	    end_date (Optional[str]): End date of the requested interval.
	    location (Optional[str]): IPS location filter.
	    catalog (Optional[str]): IPS or CMEAnalysis catalog filter.
	    notification_type (Optional[str]): Notification type filter.
	    limit_note (Optional[str]): Reserved rate-limit note, initialized to None.
	    agents (Optional[str]): Configured HTTP user-agent.
	    most_accurate_only (bool): CMEAnalysis accuracy filter flag.
	    complete_entry_only (bool): CMEAnalysis completeness filter flag.
	    speed (int): CMEAnalysis nonnegative speed filter.
	    half_angle (int): CMEAnalysis half-angle filter in degrees.
	    keyword (str): CMEAnalysis keyword filter.
	    endpoint (str): Selected DONKI endpoint.
	    active_key (str): Configured NASA key or DEMO_KEY fallback.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Any): Latest decoded DONKI JSON array or object.
	    result (Optional[Dict[str, Any]]): Latest packaged DONKI response.
	"""
	base_url: Optional[ str ]
	api_key: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	location: Optional[ str ]
	catalog: Optional[ str ]
	notification_type: Optional[ str ]
	limit_note: Optional[ str ]
	agents: Optional[ str ]
	most_accurate_only: bool
	complete_entry_only: bool
	speed: int
	half_angle: int
	keyword: str
	endpoint: str
	active_key: str
	
	def __init__( self ) -> None:
		"""Initialize provider configuration.

		Purpose:
		    Configure the DONKI base URL, load the NASA API key or DEMO_KEY fallback, initialize
		    request headers and default CME filters.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.base_url = 'https://api.nasa.gov/DONKI'
		self.api_key = cfg.NASA_API_KEY
		self.url = None
		self.params = { }
		self.mode = 'cme'
		self.start_date = ''
		self.end_date = ''
		self.location = 'ALL'
		self.catalog = 'ALL'
		self.notification_type = 'all'
		self.limit_note = None
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		self.most_accurate_only = True
		self.complete_entry_only = True
		self.speed = 0
		self.half_angle = 0
		self.keyword = ''
		self.endpoint = ''
		self.active_key = self.api_key or 'DEMO_KEY'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'api_key', 'url', 'params', 'mode', 'start_date', 'end_date',
				'location', 'catalog', 'notification_type', 'fetch_endpoint', 'fetch',
				'create_schema' ]
	
	def fetch_endpoint( self, endpoint: str, start_date: str, end_date: str, time: int=20,
			location: str='', catalog: str='', notification_type: str='',
			most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0,
			half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
		"""Retrieve a DONKI endpoint response.

		Purpose:
		    Validate the endpoint and paired date interval, add applicable IPS, CMEAnalysis, or
		    notification filters, request JSON, check provider errors, and exclude the API key from
		    returned parameters.

		Args:
		    endpoint (str): CME, CMEAnalysis, GST, IPS, FLR, SEP, MPC, RBE, HSS,
		        WSAEnlilSimulations, or notifications.
		    start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
		    time (int): HTTP request timeout in seconds. Defaults to 20.
		    location (str): Optional IPS location filter. Defaults to an empty string.
		    catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to an empty string.
		    notification_type (str): Optional notifications type filter. Defaults to an empty
		        string.
		    most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
		        True.
		    complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
		    speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
		    half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
		        0.
		    keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.

		Returns:
		    Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
		        array or object.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'most_accurate_only', most_accurate_only )
			self.most_accurate_only = most_accurate_only

			throw_if( 'complete_entry_only', complete_entry_only )
			self.complete_entry_only = complete_entry_only

			throw_if( 'endpoint', endpoint )

			throw_if( 'time', time )
			self.timeout = time
			self.endpoint = endpoint
			supported = { 'CME', 'CMEAnalysis', 'GST', 'IPS', 'FLR', 'SEP',
				'MPC', 'RBE', 'HSS', 'WSAEnlilSimulations', 'notifications' }
			if self.endpoint not in supported:
				raise ValueError( 'Unsupported NASA DONKI endpoint.' )
			self.start_date = start_date
			self.end_date = end_date
			if ( self.start_date != '' ) != ( self.end_date != '' ):
				raise ValueError( 'start_date and end_date must be supplied together.' )
			if self.start_date:
				start = dt.datetime.strptime( self.start_date, '%Y-%m-%d' ).date( )
				end = dt.datetime.strptime( self.end_date, '%Y-%m-%d' ).date( )
				if start > end:
					raise ValueError( 'start_date must precede or equal end_date.' )
			# NASA documents DEMO_KEY for limited unauthenticated use.
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { 'api_key': self.active_key }
			if self.start_date:
				self.params[ 'startDate' ] = self.start_date
				self.params[ 'endDate' ] = self.end_date
			self.location = location
			self.catalog = catalog
			self.notification_type = notification_type
			if self.endpoint == 'IPS':
				if self.location:
					self.params[ 'location' ] = self.location
				if self.catalog:
					self.params[ 'catalog' ] = self.catalog
			if self.endpoint == 'CMEAnalysis':
				self.speed = speed
				self.half_angle = half_angle
				if self.speed < 0 or not 0 <= self.half_angle <= 180:
					raise ValueError( 'CME speed and half_angle must be nonnegative; half_angle <= 180.' )
				self.params[ 'mostAccurateOnly' ] = str( self.most_accurate_only ).lower( )
				self.params[ 'completeEntryOnly' ] = str( self.complete_entry_only ).lower( )
				self.params[ 'speed' ] = self.speed
				self.params[ 'halfAngle' ] = self.half_angle
				if self.catalog:
					self.params[ 'catalog' ] = self.catalog
				self.keyword = keyword
				if self.keyword:
					self.params[ 'keyword' ] = self.keyword
			if self.endpoint == 'notifications' and self.notification_type:
				self.params[ 'type' ] = self.notification_type
			self.response = requests.get( url=self.url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, (list, dict) ):
				raise ValueError( 'NASA DONKI response must be JSON array or object.' )
			if isinstance( self.payload, dict ) and self.payload.get( 'error' ):
				raise ValueError( 'NASA DONKI returned an API error.' )
			self.result = { 'mode': self.mode, 'endpoint': self.endpoint,
				'url': self.url,
				'params': { key: value for key, value in self.params.items( )
					if key != 'api_key' }, 'data': self.payload }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'SpaceWeather'
			exception.method = "fetch_endpoint( self, endpoint: str, start_date: str, end_date: str, time: int=20, location: str='', catalog: str='', notification_type: str='', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='cme', start_date: str='', end_date: str='', time: int=20,
			location: str='ALL', catalog: str='ALL', notification_type: str='all',
			most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0,
			half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
		"""Dispatch a DONKI retrieval operation.

		Purpose:
		    Map the selected operation to its provider endpoint and delegate with date and
		    endpoint-specific filters.

		Args:
		    mode (str): cme, cme_analysis, gst, ips, flr, sep, mpc, rbe, hss, wsa_enlil, or
		        notifications. Defaults to 'cme'.
		    start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
		        empty string; omit both for provider defaults.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
		        empty string; omit both for provider defaults.
		    time (int): HTTP request timeout in seconds. Defaults to 20.
		    location (str): Optional IPS location filter. Defaults to 'ALL'.
		    catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to 'ALL'.
		    notification_type (str): Optional notifications type filter. Defaults to 'all'.
		    most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
		        True.
		    complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
		    speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
		    half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
		        0.
		    keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.

		Returns:
		    Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
		        array or object.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			
			endpoint_map = { 'cme': 'CME', 'cme_analysis': 'CMEAnalysis', 'gst': 'GST',
					'ips': 'IPS', 'flr': 'FLR', 'sep': 'SEP', 'mpc': 'MPC', 'rbe': 'RBE',
					'hss': 'HSS', 'wsa_enlil': 'WSAEnlilSimulations',
					'notifications': 'notifications' }
			
			if self.mode not in endpoint_map:
				raise ValueError( "Unsupported mode. Use 'cme', 'cme_analysis', 'gst', 'ips', "
				                  "'flr', 'sep', 'mpc', 'rbe', 'hss', 'wsa_enlil', "
				                  "or 'notifications'." )
			
			return self.fetch_endpoint( endpoint=endpoint_map[ self.mode ], start_date=start_date,
				end_date=end_date, time=time, location=location, catalog=catalog,
				notification_type=notification_type, most_accurate_only=most_accurate_only,
				complete_entry_only=complete_entry_only, speed=speed, half_angle=half_angle,
				keyword=keyword )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'SpaceWeather'
			exception.method = "fetch( self, mode: str='cme', start_date: str='', end_date: str='', time: int=20, location: str='ALL', catalog: str='ALL', notification_type: str='all', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None"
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
					'description': f'{description.strip( )} This function uses the {tool.strip( )} '
					               f'service.',
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'SpaceWeather'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
