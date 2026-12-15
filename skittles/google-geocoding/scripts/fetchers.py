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

class GoogleGeocoding( Fetcher ):
	"""Google Geocoding API adapter.

	Purpose:
	    Perform forward address, reverse coordinate, and place identifier geocoding, preserving
	    the complete decoded response and excluding the API key from returned request parameters.

	Attributes:
	    api_key (Optional[str]): Google API key loaded from configuration.
	    url (Optional[str]): Google Geocoding JSON endpoint.
	    params (Optional[Dict[str, Any]]): Latest submitted parameters, including the API key.
	    mode (Optional[str]): Forward, reverse, or place retrieval mode.
	    query (Optional[str]): Latest forward-geocoding address or location query.
	    latitude (Optional[float]): Latest reverse-geocoding latitude.
	    longitude (Optional[float]): Latest reverse-geocoding longitude.
	    place_id (Optional[str]): Latest requested Google place identifier.
	    language (Optional[str]): Requested response language.
	    region (Optional[str]): Optional region bias.
	    result_type (Optional[str]): Optional reverse-geocoding result type filter.
	    location_type (Optional[str]): Optional reverse-geocoding location type filter.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Optional[Any]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	api_key: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	query: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	place_id: Optional[ str ]
	language: Optional[ str ]
	region: Optional[ str ]
	result_type: Optional[ str ]
	location_type: Optional[ str ]
	timeout: Optional[ int ]
	agents: Optional[ str ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the Google API key and user-agent, configure the geocoding endpoint and JSON
		    headers, and initialize forward mode, English language, and a ten-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.GOOGLE_API_KEY
		self.url = 'https://maps.googleapis.com/maps/api/geocode/json'
		self.params = { }
		self.mode = 'forward'
		self.query = ''
		self.latitude = None
		self.longitude = None
		self.place_id = ''
		self.language = 'en'
		self.region = ''
		self.result_type = ''
		self.location_type = ''
		self.timeout = 10
		self.agents = cfg.AGENTS
		self.response = None
		self.payload = { }
		self.result = { }
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'url', 'params', 'mode', 'query', 'latitude', 'longitude', 'place_id',
				'language', 'region', 'result_type', 'location_type', 'timeout', 'agents',
				'response', 'payload', 'result', 'request', 'fetch_forward', 'fetch_reverse',
				'fetch_place', 'fetch', 'create_schema' ]
	
	def request( self, params: Dict[ str, Any ], time: int=10 ) -> Dict[ str, Any ] | None:
		"""Execute a Google Geocoding request.

		Purpose:
		    Require a nonempty parameter dictionary, omit None and blank strings, append the
		    configured API key, issue a GET request, and reject non-object JSON or nonempty provider
		    statuses other than OK.

		Args:
		    params (Dict[str, Any]): Nonempty geocoding parameter dictionary.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'params', params )

			
			
			
			throw_if( 'time', time )
			self.timeout = time
			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			self.params = { }
			
			for key, value in (params or { }).items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.params[ 'key' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'Google Geocoding returned an invalid response payload.' )
			status = str( self.payload.get( 'status', '' ) or '' ).strip( )
			error_message = str( self.payload.get( 'error_message', '' ) or '' ).strip( )
			if status and status != 'OK':
				detail = f' — {error_message}' if error_message else ''
				raise ValueError( f'Google Geocoding failed: {status}{detail}' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'key' },
					'status': self.payload.get( 'status', '' ) if isinstance( self.payload,
						dict ) else '',
					'results': self.payload.get( 'results', [ ] ) if isinstance( self.payload,
						dict ) else [ ],
					'raw': self.payload }
			
			return self.result
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = 'request( self, params: Dict[ str, Any ], time: int=10 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_forward( self, query: str, language: str='en', region: str='',
			time: int=10 ) -> Dict[ str, Any ] | None:
		"""Geocode an address or location query.

		Purpose:
		    Submit the query as the address parameter with the requested language and optional
		    region.

		Args:
		    query (str): Nonblank address or location query.
		    language (str): Requested response language. Defaults to 'en'.
		    region (str): Optional region bias passed to the provider. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'query', query )

			
			self.mode = 'forward'
			self.query = query
			self.language = language
			self.region = region
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'address': self.query, 'language': self.language }
			
			if self.region:
				self.params[ 'region' ] = self.region
			
			return self.request( params=self.params, time=self.timeout )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = "fetch_forward( self, query: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_reverse( self, latitude: float, longitude: float, language: str='en',
			result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
		"""Reverse-geocode geographic coordinates.

		Purpose:
		    Validate finite geographic coordinates, construct the latlng parameter, and attach
		    optional result and location type filters.

		Args:
		    latitude (float): Finite latitude in decimal degrees, from -90 through 90.
		    longitude (float): Finite longitude in decimal degrees, from -180 through 180.
		    language (str): Requested response language. Defaults to 'en'.
		    result_type (str): Optional reverse-geocoding result type filter. Defaults to an empty
		        string.
		    location_type (str): Optional reverse-geocoding location type filter. Defaults to an
		        empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'latitude', latitude )
			throw_if( 'longitude', longitude )

			
			self.mode = 'reverse'
			self.latitude = latitude
			self.longitude = longitude
			if not math.isfinite( self.latitude ) or not math.isfinite( self.longitude ) or not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
				raise ValueError( 'Latitude or longitude is outside valid geographic bounds.' )
			self.language = language
			self.result_type = result_type
			self.location_type = location_type
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'latlng': f'{self.latitude},{self.longitude}',
					'language': self.language }
			
			if self.result_type:
				self.params[ 'result_type' ] = self.result_type
			
			if self.location_type:
				self.params[ 'location_type' ] = self.location_type
			
			return self.request( params=self.params, time=self.timeout )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = "fetch_reverse( self, latitude: float, longitude: float, language: str='en', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_place( self, place_id: str, language: str='en', region: str='',
			time: int=10 ) -> Dict[ str, Any ] | None:
		"""Geocode a Google place identifier.

		Purpose:
		    Submit a place identifier with the requested language and optional region.

		Args:
		    place_id (str): Nonblank Google place identifier.
		    language (str): Requested response language. Defaults to 'en'.
		    region (str): Optional region bias passed to the provider. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'place_id', place_id )

			self.mode = 'place'
			self.place_id = place_id
			self.language = language
			self.region = region
			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'place_id': self.place_id, 'language': self.language }
			if self.region:
				self.params[ 'region' ] = self.region
			
			return self.request( params=self.params, time=self.timeout )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = "fetch_place( self, place_id: str, language: str='en', region: str='', time: int=10 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='forward', query: str='', latitude: float=0.0,
			longitude: float=0.0, place_id: str='', language: str='en', region: str='',
			result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
		"""Dispatch a geocoding operation.

		Purpose:
		    Select forward, reverse, or place mode and delegate with the corresponding query,
		    coordinates, or place identifier.

		Args:
		    mode (str): forward, reverse, or place. Defaults to 'forward'.
		    query (str): Address or location query. Defaults to an empty string; required in forward
		        mode.
		    latitude (float): Finite latitude in decimal degrees, from -90 through 90. Defaults to
		        0.0.
		    longitude (float): Finite longitude in decimal degrees, from -180 through 180. Defaults
		        to 0.0.
		    place_id (str): Google place identifier. Defaults to an empty string; required in place
		        mode.
		    language (str): Requested response language. Defaults to 'en'.
		    region (str): Optional region bias passed to the provider. Defaults to an empty string.
		    result_type (str): Optional reverse-geocoding result type filter. Defaults to an empty
		        string.
		    location_type (str): Optional reverse-geocoding location type filter. Defaults to an
		        empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			if self.mode == 'forward':
				return self.fetch_forward( query=query, language=language, region=region,
					time=time )
			
			if self.mode == 'reverse':
				return self.fetch_reverse( latitude=latitude, longitude=longitude,
					language=language, result_type=result_type, location_type=location_type,
					time=time )
			
			if self.mode == 'place':
				return self.fetch_place( place_id=place_id, language=language, region=region,
					time=time )
			
			raise ValueError( "Unsupported geocoding mode. Use 'forward', 'reverse', or 'place'." )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = "fetch( self, mode: str='forward', query: str='', latitude: float=0.0, longitude: float=0.0, place_id: str='', language: str='en', region: str='', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None"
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
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleGeocoding'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
