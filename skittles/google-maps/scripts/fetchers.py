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
