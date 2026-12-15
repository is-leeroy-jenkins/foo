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

class GoogleMaps( Fetcher ):
	"""Google Maps geocoding, address validation, and directions adapter.

	Purpose:
	    Perform forward and reverse geocoding, validate postal address lines, and retrieve the
	    first available route using configured Google credentials.

	Attributes:
	    file_path (Optional[str]): Reserved filesystem path, initialized to None.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    num_results (Optional[int]): Reserved result count, initialized to None.
	    api_key (Optional[str]): Google API key loaded from configuration.
	    mode (Optional[str]): Requested directions travel mode.
	    latitude (Optional[float]): Current geographic latitude in decimal degrees.
	    longitude (Optional[float]): Current geographic longitude in decimal degrees.
	    coordinates (Optional[Tuple[float, float]]): Current latitude and longitude pair.
	    address (Optional[str]): Address submitted to or returned by geocoding.
	    address_lines (Optional[List[str]]): Postal address lines submitted for address validation.
	    origin (Optional[str]): Directions starting location.
	    destination (Optional[str]): Directions destination.
	    directions (Optional[Dict[str, Any]]): First route returned by the directions API, or an
	        empty dictionary.
	    params (Optional[Dict[str, Any]]): Latest HTTP query parameters, including the API key.
	    payload (Optional[Any]): Latest decoded provider response or address-validation request
	        body.
	    result (Optional[Any]): Latest coordinates, formatted address, validation response, or
	        route.
	    agents (Optional[str]): Configured HTTP user-agent.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    url (Optional[str]): Latest service endpoint URL.
	    response (Optional[Response]): Latest HTTP response.
	"""
	file_path: Optional[ str ]
	headers: Optional[ Dict[ str, Any ] ]
	num_results: Optional[ int ]
	api_key: Optional[ str ]
	mode: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	coordinates: Optional[ Tuple[ float, float ] ]
	address: Optional[ str ]
	address_lines: Optional[ List[ str ] ]
	origin: Optional[ str ]
	destination: Optional[ str ]
	directions: Optional[ Dict[ str, Any ] ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Any ]
	agents: Optional[ str ]
	timeout: Optional[ int ]
	
	def __init__( self ) -> None:
		"""Initialize Google Maps service configuration.

		Purpose:
		    Load the configured Google API key and user-agent, establish JSON headers and a ten-second
		    timeout, and initialize geocoding, address validation, and route state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.GOOGLE_API_KEY
		self.headers = { }
		self.params = { }
		self.longitude = None
		self.latitude = None
		self.mode = None
		self.url = None
		self.file_path = None
		self.coordinates = None
		self.address = None
		self.address_lines = [ ]
		self.origin = None
		self.destination = None
		self.directions = { }
		self.response = None
		self.payload = { }
		self.result = None
		self.timeout = 10
		self.num_results = None
		self.agents = cfg.AGENTS
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed Google Maps members.

		Purpose:
		    Provide the explicit attribute and service method names returned by dir().

		Returns:
		    List[str]: Ordered Google Maps member names.
		"""
		return [ 'file_path', 'headers', 'num_results', 'api_key', 'mode', 'latitude', 'longitude',
				'coordinates', 'address', 'address_lines', 'origin', 'destination', 'directions',
				'params', 'payload', 'result', 'agents', 'timeout', 'response', 'url',
				'geocode_location', 'geocode_coordinates', 'validate_address',
				'request_directions',
				'create_schema' ]
	
	def geocode_location( self, address: str ) -> Tuple[ float, float ]:
		"""Resolve an address to geographic coordinates.

		Purpose:
		    Submit an address to the Geocoding API, check HTTP and provider status, select the first
		    result, and store its latitude and longitude.

		Args:
		    address (str): Nonblank address or location text.

		Returns:
		    Tuple[float, float]: Latitude followed by longitude in decimal degrees.

		Raises:
		    Error: Raised when validation, HTTP retrieval, provider status, response structure, or
		        coordinate extraction fails.
		"""
		try:
			throw_if( 'address', address )
			self.address = address
			self.url = 'https://maps.googleapis.com/maps/api/geocode/json'
			self.params = { 'address': self.address, 'key': self.api_key }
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
			results = self.payload.get( 'results', [ ] )
			if not results:
				raise ValueError( 'Google Geocoding returned no results for the address.' )
			
			location = results[ 0 ].get( 'geometry', { } ).get( 'location', { } )
			self.latitude = location[ 'lat' ]
			self.longitude = location[ 'lng' ]
			self.coordinates = (self.latitude, self.longitude)
			self.result = self.coordinates
			return self.coordinates
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleMaps'
			exception.method = 'geocode_location( self, address: str ) -> Tuple[ float, float ]'
			Logger( ).write( exception )
			raise exception
	
	def geocode_coordinates( self, lat: float, long: float ) -> str | None:
		"""Resolve geographic coordinates to an address.

		Purpose:
		    Submit the latitude and longitude to the Geocoding API and retain the formatted address
		    from the first returned result.

		Args:
		    lat (float): Latitude in decimal degrees.
		    long (float): Longitude in decimal degrees.

		Returns:
		    str: Formatted address from the first result, or an empty string if that result has no
		        formatted address.

		Raises:
		    Error: Raised when validation, HTTP retrieval, JSON decoding, or address extraction fails,
		        including when no results are returned.
		"""
		try:
			throw_if( 'lat', lat )
			throw_if( 'long', long )
			self.latitude = lat
			self.longitude = long
			self.coordinates = (self.latitude, self.longitude)
			self.url = 'https://maps.googleapis.com/maps/api/geocode/json'
			self.params = { 'latlng': f'{self.latitude},{self.longitude}', 'key': self.api_key }
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			results = self.payload.get( 'results', [ ] ) if isinstance( self.payload, dict ) else\
				[ ]
			
			if not results:
				raise ValueError( 'No address results were returned for the coordinates.' )
			
			self.address = str( results[ 0 ].get( 'formatted_address', '' ) )
			self.result = self.address
			return self.address
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleMaps'
			exception.method = 'geocode_coordinates( self, lat: float, long: float ) -> str | None'
			Logger( ).write( exception )
			raise exception
	
	def validate_address( self, address: List[ str ] ) -> Dict[ Any, Any ] | None:
		"""Submit postal address lines for validation.

		Purpose:
		    Send the supplied address lines as JSON to the Address Validation API and retain its
		    decoded response.

		Args:
		    address (List[str]): Nonempty list of postal address lines.

		Returns:
		    Dict[Any, Any]: Decoded Address Validation API response, including any provider validation
		        findings.

		Raises:
		    Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
		"""
		try:
			throw_if( 'address', address )
			self.address_lines = address
			self.url = 'https://addressvalidation.googleapis.com/v1:validateAddress'
			self.params = { 'key': self.api_key }
			self.payload = { 'address': { 'addressLines': self.address_lines } }
			self.response = requests.post( url=self.url, params=self.params, json=self.payload,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.result = self.response.json( )
			return self.result
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleMaps'
			exception.method = 'validate_address( self, *args ) -> Dict[ Any, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def request_directions( self, origin: str, destination: str, mode: str='driving' ) -> Dict[ str, Any ] | None:
		"""Retrieve directions between two locations.

		Purpose:
		    Submit origin, destination, and travel mode to the Directions API and retain the first
		    route when one is available.

		Args:
		    origin (str): Nonblank starting location.
		    destination (str): Nonblank destination location.
		    mode (str): Nonblank provider travel mode. Defaults to 'driving'.

		Returns:
		    Dict[str, Any]: First route dictionary, or an empty dictionary when no route is returned.

		Raises:
		    Error: Raised when validation, HTTP retrieval, JSON decoding, or route extraction fails.
		"""
		try:
			throw_if( 'origin', origin )
			throw_if( 'destination', destination )
			throw_if( 'mode', mode )
			self.origin = origin
			self.destination = destination
			self.mode = mode
			self.url = 'https://maps.googleapis.com/maps/api/directions/json'
			self.params = { 'origin': self.origin, 'destination': self.destination,
					'mode': self.mode, 'key': self.api_key }
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			routes = self.payload.get( 'routes', [ ] ) if isinstance( self.payload, dict ) else [ ]
			self.directions = routes[ 0 ] if routes else { }
			self.result = self.directions
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleMaps'
			exception.method = "request_directions( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible tool schema with the function name, service-qualified
		    description, parameter properties, and required argument names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Nonempty parameter-property definitions.
		    required (list[str] | None): Required argument names; None selects all property names.

		Returns:
		    Dict[str, Any]: Function name, description, and nested parameter schema.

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
			exception.cause = 'GoogleMaps'
			exception.method = 'create_schema( self, **args ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception

class GoogleWeather( Fetcher ):
	"""Google Weather API retrieval adapter.

	Purpose:
	    Geocode addresses through GoogleMaps and retrieve current conditions, hourly and daily
	    forecasts, hourly history, or public weather alerts. Preserve the decoded provider object
	    and request metadata while omitting the API key from returned parameters.

	Attributes:
	    gmaps (Optional[GoogleMaps]): GoogleMaps instance used for forward geocoding.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    api_key (Optional[str]): Weather API key loaded from configuration.
	    mode (Optional[str]): Selected weather retrieval operation.
	    latitude (Optional[float]): Resolved latitude in decimal degrees.
	    longitude (Optional[float]): Resolved longitude in decimal degrees.
	    coordinates (Optional[Tuple[float, float]]): Resolved latitude and longitude pair.
	    address (Optional[str]): Latest address submitted for geocoding.
	    params (Optional[Dict[str, Any]]): Latest request parameters, including the API key.
	    response (Optional[Response]): Latest weather HTTP response.
	    payload (Optional[Dict[str, Any]]): Latest decoded weather JSON object.
	    result (Optional[Dict[str, Any]]): Packaged weather response with request metadata.
	    units_system (Optional[str]): Requested measurement system.
	    language_code (Optional[str]): Requested response language.
	    hours (Optional[int]): Requested forecast or historical hours.
	    days (Optional[int]): Requested forecast days.
	    path (Optional[str]): Weather API endpoint path.
	    request_url (str): Complete weather endpoint URL.
	    agents (Optional[str]): Configured HTTP user-agent.
	    url (Optional[str]): Base Google Weather API URL.
	    timeout (Optional[int]): Weather HTTP request timeout in seconds.
	"""
	gmaps: Optional[ GoogleMaps ]
	headers: Optional[ Dict[ str, Any ] ]
	api_key: Optional[ str ]
	mode: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	coordinates: Optional[ Tuple[ float, float ] ]
	address: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	response: Optional[ Response ]
	payload: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	units_system: Optional[ str ]
	language_code: Optional[ str ]
	hours: Optional[ int ]
	days: Optional[ int ]
	path: Optional[ str ]
	request_url: str
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize weather retrieval configuration.

		Purpose:
		    Load the configured weather API key, create the GoogleMaps geocoder, and initialize JSON
		    headers, a ten-second timeout, metric units, English language, and empty response state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.GOOGLE_WEATHER_API_KEY
		self.headers = { }
		self.gmaps = GoogleMaps( )
		self.mode = None
		self.url = 'https://weather.googleapis.com/v1'
		self.longitude = 0.0
		self.latitude = 0.0
		self.coordinates = (0.0, 0.0)
		self.address = None
		self.params = { }
		self.response = None
		self.payload = { }
		self.result = { }
		self.timeout = 10
		self.units_system = 'METRIC'
		self.language_code = 'en'
		self.hours = None
		self.days = None
		self.path = None
		self.request_url = ''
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
		return [ 'api_key', 'url', 'timeout', 'headers', 'gmaps', 'mode', 'latitude', 'longitude',
				'coordinates', 'address', 'params', 'response', 'payload', 'result',
				'units_system',
				'language_code', 'hours', 'days', 'path', 'request_url', 'agents', 'resolve_coordinates',
				'request', 'package_response', 'fetch_current', 'fetch_hourly_forecast',
				'fetch_daily_forecast', 'fetch_hourly_history', 'fetch_alerts' ]
	
	def resolve_coordinates( self, address: str ) -> Tuple[ float, float ]:
		"""Resolve an address to coordinates.

		Purpose:
		    Delegate forward geocoding to GoogleMaps and retain the resolved geographic coordinates.

		Args:
		    address (str): Nonblank location or address to geocode.

		Returns:
		    Tuple[float, float]: Latitude followed by longitude in decimal degrees.

		Raises:
		    Error: Raised when validation or geocoding fails.
		"""
		try:
			throw_if( 'address', address )
			self.address = address
			lat, lng = self.gmaps.geocode_location( address=self.address )
			self.latitude = lat
			self.longitude = lng
			self.coordinates = (self.latitude, self.longitude)
			return self.coordinates
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = 'resolve_coordinates( self, address: str ) -> Tuple[ float, float ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, path: str, params: Dict[ str, Any ], time: int=10 ) -> Dict[ str, Any ]:
		"""Execute a weather endpoint request.

		Purpose:
		    Remove None and blank string parameters, add the configured API key, perform an HTTP GET
		    request, check its status, and package the decoded JSON object.

		Args:
		    path (str): Nonblank weather API endpoint path relative to the base URL.
		    params (Dict[str, Any]): Nonempty dictionary of endpoint query parameters.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'path', path )
			throw_if( 'params', params )
			throw_if( 'time', time )
			self.path = path
			self.timeout = time
			self.params = { }
			for key, value in params.items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.params[ 'key' ] = self.api_key
			self.request_url = f'{self.url}/{self.path.lstrip( "/" )}'
			self.response = requests.get( url=self.request_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'Google Weather response must be a JSON object.' )

			self.result = { 'mode': self.mode, 'url': self.request_url,
				'params': { key: value for key, value in self.params.items( )
					if key != 'key' }, 'data': self.payload }
			
			return self.result
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = 'request( self, **args ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self ) -> Dict[ str, Any ]:
		"""Return the packaged weather response.

		Purpose:
		    Return the existing result when it contains data; otherwise reconstruct it from the
		    retained endpoint, request parameters, and payload.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when response packaging fails.
		"""
		try:
			if not isinstance( self.result, dict ):
				self.result = { }
			
			if 'data' not in self.result:
				self.result = { 'mode': self.mode,
					'url': f'{self.url}/{self.path}' if self.path else self.url,
					'params': { key: value for key, value in self.params.items( )
						if key != 'key' }, 'data': self.payload or { } }
			
			return self.result
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = 'package_response( self ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_current( self, address: str, units_system: str='METRIC', language_code: str='en',
			time: int=10 ) -> Dict[ str, Any ] | None:
		"""Retrieve current weather conditions.

		Purpose:
		    Resolve the address and request current conditions using the specified measurement system
		    and language.

		Args:
		    address (str): Nonblank location or address to geocode.
		    units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
		    language_code (str): Nonblank response language code. Defaults to 'en'.
		    time (int): Weather HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'address', address )
			self.address = address
			throw_if( 'units_system', units_system )
			throw_if( 'language_code', language_code )
			throw_if( 'time', time )
			self.mode = 'current'
			self.units_system = units_system
			self.language_code = language_code
			self.timeout = time
			self.latitude, self.longitude = self.resolve_coordinates( self.address )
			self.params = { 'location.latitude': self.latitude,
					'location.longitude': self.longitude, 'unitsSystem': self.units_system,
					'languageCode': self.language_code }
			
			self.request( path='currentConditions:lookup', params=self.params, time=self.timeout )
			return self.package_response( )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = "fetch_current( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_hourly_forecast( self, address: str, hours: int=24, units_system: str='METRIC',
			language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
		"""Retrieve an hourly weather forecast.

		Purpose:
		    Validate the forecast horizon, geocode the address, and request hourly forecast data.

		Args:
		    address (str): Nonblank location or address to geocode.
		    hours (int): Forecast horizon from 1 through 240 hours. Defaults to 24.
		    units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
		    language_code (str): Nonblank response language code. Defaults to 'en'.
		    time (int): Weather HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'address', address )
			throw_if( 'hours', hours )
			throw_if( 'units_system', units_system )
			throw_if( 'language_code', language_code )
			throw_if( 'time', time )
			self.address = address
			self.mode = 'hourly_forecast'
			self.hours = hours
			self.units_system = units_system
			self.language_code = language_code
			self.timeout = time
			if self.hours < 1 or self.hours > 240:
				raise ValueError( 'hours must be between 1 and 240.' )
			
			self.latitude, self.longitude = self.resolve_coordinates( self.address )
			self.params = { 'location.latitude': self.latitude,
					'location.longitude': self.longitude, 'hours': self.hours,
					'unitsSystem': self.units_system, 'languageCode': self.language_code }
			
			self.request( path='forecast/hours:lookup', params=self.params, time=self.timeout )
			return self.package_response( )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = "fetch_hourly_forecast( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_daily_forecast( self, address: str, days: int=5, units_system: str='METRIC',
			language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
		"""Retrieve a daily weather forecast.

		Purpose:
		    Validate the forecast horizon, geocode the address, and request daily forecast data.

		Args:
		    address (str): Nonblank location or address to geocode.
		    days (int): Forecast horizon from 1 through 10 days. Defaults to 5.
		    units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
		    language_code (str): Nonblank response language code. Defaults to 'en'.
		    time (int): Weather HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'address', address )
			self.address = address
			throw_if( 'days', days )
			throw_if( 'units_system', units_system )
			throw_if( 'language_code', language_code )
			throw_if( 'time', time )
			self.mode = 'daily_forecast'
			self.days = days
			self.units_system = units_system
			self.language_code = language_code
			self.timeout = time
			if self.days < 1 or self.days > 10:
				raise ValueError( 'days must be between 1 and 10.' )
			
			self.latitude, self.longitude = self.resolve_coordinates( self.address )
			self.params = { 'location.latitude': self.latitude,
					'location.longitude': self.longitude, 'days': self.days,
					'unitsSystem': self.units_system, 'languageCode': self.language_code }
			
			self.request( path='forecast/days:lookup', params=self.params, time=self.timeout )
			return self.package_response( )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = "fetch_daily_forecast( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_hourly_history( self, address: str, hours: int=24, units_system: str='METRIC',
			language_code: str='en', time: int=10 ) -> Dict[ str, Any ] | None:
		"""Retrieve historical hourly weather.

		Purpose:
		    Validate the historical horizon, geocode the address, and request hourly weather history.

		Args:
		    address (str): Nonblank location or address to geocode.
		    hours (int): Historical horizon from 1 through 24 hours. Defaults to 24.
		    units_system (str): Nonblank provider measurement-system setting. Defaults to 'METRIC'.
		    language_code (str): Nonblank response language code. Defaults to 'en'.
		    time (int): Weather HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'address', address )
			throw_if( 'hours', hours )
			throw_if( 'units_system', units_system )
			throw_if( 'language_code', language_code )
			throw_if( 'time', time )
			self.address = address
			self.mode = 'hourly_history'
			self.hours = hours
			self.units_system = units_system
			self.language_code = language_code
			self.timeout = time
			if self.hours < 1 or self.hours > 24:
				raise ValueError( 'hours must be between 1 and 24 for hourly history.' )
			
			self.latitude, self.longitude = self.resolve_coordinates( self.address )
			self.params = { 'location.latitude': self.latitude,
					'location.longitude': self.longitude, 'hours': self.hours,
					'unitsSystem': self.units_system, 'languageCode': self.language_code }
			
			self.request( path='history/hours:lookup', params=self.params, time=self.timeout )
			return self.package_response( )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = "fetch_hourly_history( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_alerts( self, address: str, language_code: str='en', time: int=10 ) -> (Dict[ str, Any ] | None):
		"""Retrieve public weather alerts.

		Purpose:
		    Resolve the address and request public alerts in the selected language.

		Args:
		    address (str): Nonblank location or address to geocode.
		    language_code (str): Nonblank response language code. Defaults to 'en'.
		    time (int): Weather HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Response containing mode, endpoint URL, request parameters without the API
		        key, and decoded weather data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'address', address )
			throw_if( 'language_code', language_code )
			throw_if( 'time', time )
			self.address = address
			self.mode = 'alerts'
			self.language_code = language_code
			self.timeout = time
			self.latitude, self.longitude = self.resolve_coordinates( self.address )
			self.params = { 'location.latitude': self.latitude,
					'location.longitude': self.longitude, 'languageCode': self.language_code }
			
			self.request( path='publicAlerts:lookup', params=self.params, time=self.timeout )
			return self.package_response( )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleWeather'
			exception.method = "fetch_alerts( self, **args ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
