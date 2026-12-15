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

class OpenSky( Fetcher ):
	"""OpenSky Network state, flight, and aircraft track adapter.

	Purpose:
	    Retrieve aircraft state vectors, historical aircraft flights, airport arrivals and
	    departures, and aircraft tracks through OpenSky API endpoints, using OAuth2 client
	    credentials when configured and shaping provider responses into dictionaries.

	Attributes:
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    base_url (Optional[str]): Base provider API URL.
	    token_url (Optional[str]): OAuth2 client-credentials token endpoint.
	    client_id (Optional[str]): Configured OpenSky OAuth2 client identifier.
	    client_secret (Optional[str]): Configured OAuth2 client secret or legacy credentials
	        fallback.
	    access_token (Optional[str]): Latest OAuth2 bearer access token, or None.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected supported OpenSky API path.
	    icao24 (Optional[str]): Selected normalized six-character hexadecimal aircraft address.
	    airport (Optional[str]): Selected normalized four-character airport code.
	    begin (Optional[int]): Beginning Unix epoch seconds for flight queries.
	    end (Optional[int]): Ending Unix epoch seconds for flight queries.
	    time_value (Optional[int]): Optional snapshot or track Unix epoch seconds.
	    lamin (Optional[float]): Minimum bounding latitude.
	    lomin (Optional[float]): Minimum bounding longitude.
	    lamax (Optional[float]): Maximum bounding latitude.
	    lomax (Optional[float]): Maximum bounding longitude.
	    extended (Optional[bool]): Extended state-vector request flag.
	    params (Optional[Dict[str, Any]]): Latest request parameters or descriptive request
	        metadata.
	    payload (Optional[Any]): Latest decoded API response, which may be an object, list, or
	        None.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP headers, including a bearer token after
	        successful authentication.
	"""
	token_url: Optional[ str ]
	base_url: Optional[ str ]
	client_id: Optional[ str ]
	client_secret: Optional[ str ]
	access_token: Optional[ str ]
	mode: Optional[ str ]
	endpoint: Optional[ str ]
	icao24: Optional[ str ]
	airport: Optional[ str ]
	begin: Optional[ int ]
	end: Optional[ int ]
	time_value: Optional[ int ]
	lamin: Optional[ float ]
	lomin: Optional[ float ]
	lamax: Optional[ float ]
	lomax: Optional[ float ]
	extended: Optional[ bool ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured OpenSky client ID and client secret (or legacy credential fallback),
		    configure API and OAuth2 endpoints and JSON headers, initialize states_bbox mode and
		    empty filter state, and set a twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.timeout = 20
		self.base_url = 'https://opensky-network.org/api'
		self.token_url = ('https://auth.opensky-network.org/auth/realms/opensky-network/'
		                  'protocol/openid-connect/token')
		self.client_id = cfg.OPENSKY_API_CLIENT_ID
		self.client_secret = cfg.OPENSKY_API_CLIENT_SECRET or cfg.OPENSKY_API_CREDENTIALS
		self.access_token = None
		self.mode = 'states_bbox'
		self.endpoint = ''
		self.icao24 = ''
		self.airport = ''
		self.begin = None
		self.end = None
		self.time_value = None
		self.lamin = None
		self.lomin = None
		self.lamax = None
		self.lomax = None
		self.extended = False
		self.params = { }
		self.payload = None
		self.result = { }
		self.response = None
		self.url = None
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents, }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'timeout', 'headers', 'response', 'url', 'result', 'query', 'token_url',
				'base_url', 'client_id', 'client_secret', 'access_token', 'mode', 'endpoint',
				'icao24', 'airport', 'begin', 'end', 'time_value', 'lamin', 'lomin', 'lamax',
				'lomax', 'extended', 'params', 'payload', 'agents', 'validate_mode',
				'validate_endpoint', 'validate_icao24', 'validate_airport', 'validate_epoch',
				'validate_time_range', 'validate_latitude', 'validate_longitude', 'validate_bbox',
				'authenticate', 'request', 'normalize_states',
				'normalize_flights', 'normalize_track', 'fetch_states', 'fetch_flights_aircraft',
				'fetch_arrivals_airport', 'fetch_departures_airport', 'fetch_track_aircraft',
				'fetch', 'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate an OpenSky retrieval mode.

		Purpose:
		    Trim and lowercase the supplied mode and accept only supported state, flight, arrival,
		    departure, and track operations.

		Args:
		    mode (str): states_bbox, flights_aircraft, arrivals_airport, departures_airport, or
		        track_aircraft; trimmed and lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			value = mode.strip( ).lower( )
			allowed = { 'states_bbox', 'flights_aircraft', 'arrivals_airport',
					'departures_airport',
					'track_aircraft' }
			
			if value not in allowed:
				raise ValueError( "Unsupported OpenSky mode. Use 'states_bbox', "
				                  "'flights_aircraft', 'arrivals_airport', "
				                  "'departures_airport', or 'track_aircraft'." )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate an OpenSky endpoint.

		Purpose:
		    Trim whitespace, reject full URLs and parent-directory markers, and require an exact
		    supported API path.

		Args:
		    endpoint (str): One of /states/all, /flights/aircraft, /flights/arrival,
		        /flights/departure, or /tracks/all.

		Returns:
		    str: Trimmed accepted endpoint.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			value = endpoint.strip( )
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'endpoint must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'endpoint cannot contain parent-directory markers.' )
			
			allowed = { '/states/all', '/flights/aircraft', '/flights/arrival',
					'/flights/departure', '/tracks/all' }
			
			if value not in allowed:
				raise ValueError( 'Unsupported OpenSky endpoint path.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_icao24( self, icao24: str ) -> str:
		"""Validate an aircraft address.

		Purpose:
		    Trim and lowercase the input and require six hexadecimal characters.

		Args:
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.

		Returns:
		    str: Normalized aircraft address.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'icao24', icao24 )
			value = icao24.strip( ).lower( )
			if not re.fullmatch( r'[0-9a-f]{6}', value ):
				raise ValueError( 'icao24 must be a six-character hexadecimal address.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_icao24( self, icao24: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_airport( self, airport: str ) -> str:
		"""Validate an airport code.

		Purpose:
		    Trim and uppercase the input and require four letters or digits.

		Args:
		    airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.

		Returns:
		    str: Normalized airport code.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'airport', airport )
			value = airport.strip( ).upper( )
			if not re.fullmatch( r'[A-Z0-9]{4}', value ):
				raise ValueError( 'airport must be a four-character ICAO airport code.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_airport( self, airport: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_epoch( self, name: str, value: Any ) -> int:
		"""Validate a Unix epoch argument.

		Purpose:
		    Require a nonnegative integer, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Nonnegative Unix epoch seconds.

		Returns:
		    int: Original accepted epoch value.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )

			
			throw_if( name, value )

			if type( value ) is not int or value < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_epoch( self, name: str, value: Any ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_time_range( self, begin: int, end: int ) -> Tuple[ int, int ]:
		"""Validate a flight query interval.

		Purpose:
		    Validate both epoch values and require begin strictly less than end.

		Args:
		    begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
		        are rejected.
		    end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
		        rejected.

		Returns:
		    Tuple[int, int]: Original accepted beginning and ending epoch seconds.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			start = self.validate_epoch( 'begin', begin )
			stop = self.validate_epoch( 'end', end )
			
			if start >= stop:
				raise ValueError( 'begin must be less than end.' )
			
			return start, stop
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_time_range( self, begin: int, end: int ) -> Tuple[ int, int ]'
			Logger( ).write( exception )
			raise exception
	
	def validate_latitude( self, name: str, value: Any ) -> float:
		"""Validate a latitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic latitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted numeric latitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )

			
			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -90.0 or value > 90.0:
				raise ValueError( f'{name} must be between -90 and 90.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_latitude( self, name: str, value: Any ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_longitude( self, name: str, value: Any ) -> float:
		"""Validate a longitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic longitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted numeric longitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )

			
			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -180.0 or value > 180.0:
				raise ValueError( f'{name} must be between -180 and 180.' )
			
			return value
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_longitude( self, name: str, value: Any ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_bbox( self, lamin: float, lomin: float, lamax: float,
			lomax: float ) -> Tuple[ float, float, float, float ]:
		"""Validate a geographic bounding box.

		Purpose:
		    Validate all four coordinates and require strict increasing latitude and longitude
		    bounds.

		Args:
		    lamin (float): Finite minimum latitude from -90 through 90 degrees; booleans are
		        rejected.
		    lomin (float): Finite minimum longitude from -180 through 180 degrees; booleans are
		        rejected.
		    lamax (float): Finite maximum latitude from -90 through 90 degrees, greater than lamin;
		        booleans are rejected.
		    lomax (float): Finite maximum longitude from -180 through 180 degrees, greater than
		        lomin; booleans are rejected.

		Returns:
		    Tuple[float, float, float, float]: Original accepted minimum latitude, minimum
		        longitude, maximum latitude, and maximum longitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			min_lat = self.validate_latitude( 'lamin', lamin )
			min_lon = self.validate_longitude( 'lomin', lomin )
			max_lat = self.validate_latitude( 'lamax', lamax )
			max_lon = self.validate_longitude( 'lomax', lomax )
			
			if min_lat >= max_lat:
				raise ValueError( 'lamin must be less than lamax.' )
			
			if min_lon >= max_lon:
				raise ValueError( 'lomin must be less than lomax.' )
			
			return min_lat, min_lon, max_lat, max_lon
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'validate_bbox( self, lamin: float, lomin: float, lamax: float, lomax: float ) -> Tuple[ float, float, float, float ]'
			Logger( ).write( exception )
			raise exception
	
	def authenticate( self ) -> str | None:
		"""Obtain an OpenSky OAuth2 access token.

		Purpose:
		    Return None when either credential is absent; otherwise POST client credentials, check
		    HTTP status, require a JSON object with a truthy access_token, and retain the bearer
		    token and Authorization header.

		Returns:
		    str | None: Access token from the provider, or None when credentials are absent.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if not self.client_id or not self.client_secret:
				return None
			
			self.response = requests.post( url=self.token_url, data={
					'grant_type': 'client_credentials', 'client_id': self.client_id,
					'client_secret': self.client_secret, }, headers={ 'Accept': 'application/json',
					'User-Agent': self.agents, }, timeout=self.timeout )
			self.response.raise_for_status( )
			token_payload = self.response.json( )
			if not isinstance( token_payload, dict ):
				raise ValueError( 'OpenSky OAuth2 returned invalid JSON.' )
			self.access_token = token_payload.get( 'access_token', None )
			if not self.access_token:
				raise ValueError( 'OpenSky OAuth2 response omitted access_token.' )
			if self.access_token:
				self.headers[ 'Authorization' ] = f'Bearer {self.access_token}'
			
			return self.access_token
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'authenticate( self ) -> str | None'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Dict[ str, Any ] | None = None ) -> Any:
		"""Execute an OpenSky API request.

		Purpose:
		    Validate endpoint and optional parameters, clear previous bearer authorization,
		    authenticate again when credentials exist, omit None and blank strings, issue a GET
		    using the retained timeout, and validate endpoint-specific response structure.

		Args:
		    endpoint (str): One of /states/all, /flights/aircraft, /flights/arrival,
		        /flights/departure, or /tracks/all.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.

		Returns:
		    Any: Decoded provider JSON; state object, flight record list, or track object or None
		        depending on endpoint.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.endpoint = self.validate_endpoint( endpoint )
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			self.headers.pop( 'Authorization', None )
			self.access_token = None
			self.authenticate( )
			self.url = f'{self.base_url}{self.endpoint}'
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
			if isinstance( self.payload, dict ) and (self.payload.get( 'error' ) or self.payload.get( 'errors' )):
				raise ValueError( 'OpenSky returned an API error.' )
			if self.endpoint == '/states/all' and (not isinstance( self.payload, dict ) or not isinstance( self.payload.get( 'states' ), (list, type( None )) )):
				raise ValueError( 'OpenSky states response is invalid.' )
			if self.endpoint.startswith( '/flights/' ) and (not isinstance( self.payload, list ) or any( not isinstance( item, dict ) for item in self.payload )):
				raise ValueError( 'OpenSky flights response is invalid.' )
			if self.endpoint == '/tracks/all' and self.payload is not None and (not isinstance( self.payload, dict ) or not isinstance( self.payload.get( 'path', [] ), list )):
				raise ValueError( 'OpenSky track response is invalid.' )
			return self.payload
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'request( self, endpoint: str, params: Dict[ str, Any ] | None = None ) -> Any'
			Logger( ).write( exception )
			raise exception
	
	def normalize_states( self, payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
		"""Shape OpenSky aircraft state vectors.

		Purpose:
		    Map the first seventeen positional state-vector fields to named dictionary keys, trim
		    callsigns, use None for missing positions, and skip non-list entries. Additional
		    positional fields are not retained.

		Args:
		    payload (Dict[str, Any] | None): Decoded state response object or None.

		Returns:
		    Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
		        dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			states = [ ]
			if isinstance( payload, dict ):
				states = payload.get( 'states', [ ] ) or [ ]
			
			items: List[ Dict[ str, Any ] ] = [ ]
			for row in states:
				if not isinstance( row, list ):
					continue
				
				items.append( { 'icao24': row[ 0 ] if len( row ) > 0 else None, 'callsign': (
					str( row[ 1 ] ).strip( ) if len( row ) > 1 and row[ 1 ] is not None else None),
						'origin_country': row[ 2 ] if len( row ) > 2 else None,
						'time_position': row[ 3 ] if len( row ) > 3 else None,
						'last_contact': row[ 4 ] if len( row ) > 4 else None,
						'longitude': row[ 5 ] if len( row ) > 5 else None,
						'latitude': row[ 6 ] if len( row ) > 6 else None,
						'baro_altitude_m': row[ 7 ] if len( row ) > 7 else None,
						'on_ground': row[ 8 ] if len( row ) > 8 else None,
						'velocity_mps': row[ 9 ] if len( row ) > 9 else None,
						'true_track_deg': row[ 10 ] if len( row ) > 10 else None,
						'vertical_rate_mps': row[ 11 ] if len( row ) > 11 else None,
						'sensors': row[ 12 ] if len( row ) > 12 else None,
						'geo_altitude_m': row[ 13 ] if len( row ) > 13 else None,
						'squawk': row[ 14 ] if len( row ) > 14 else None,
						'spi': row[ 15 ] if len( row ) > 15 else None,
						'position_source': row[ 16 ] if len( row ) > 16 else None, } )
			
			self.result = { 'mode': 'states_bbox',
					'time': payload.get( 'time', None ) if isinstance( payload, dict ) else None,
					'count': len( items ), 'items': items, }
			
			return self.result
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'normalize_states( self, payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def normalize_flights( self, payload: List[ Dict[ str, Any ] ] | None,
			mode: str ) -> Dict[ str, Any ] | None:
		"""Shape OpenSky flight records.

		Purpose:
		    Skip non-dictionary records and map provider fields to named keys for aircraft,
		    callsign, first and last seen times, estimated airports, distances and candidate counts.

		Args:
		    payload (List[Dict[str, Any]] | None): Decoded flight records or None.
		    mode (str): Operation label included in the result.

		Returns:
		    Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			items: List[ Dict[ str, Any ] ] = [ ]
			
			for row in payload or [ ]:
				if not isinstance( row, dict ):
					continue
				
				items.append( { 'icao24': row.get( 'icao24' ), 'first_seen': row.get(
					'firstSeen' ),
						'est_departure_airport': row.get( 'estDepartureAirport' ),
						'last_seen': row.get( 'lastSeen' ),
						'est_arrival_airport': row.get( 'estArrivalAirport' ),
						'callsign': row.get( 'callsign' ),
						'est_departure_airport_horiz_distance_m': row.get(
							'estDepartureAirportHorizDistance' ),
						'est_departure_airport_vert_distance_m': row.get(
							'estDepartureAirportVertDistance' ),
						'est_arrival_airport_horiz_distance_m': row.get(
							'estArrivalAirportHorizDistance' ),
						'est_arrival_airport_vert_distance_m': row.get(
							'estArrivalAirportVertDistance' ),
						'departure_airport_candidates_count': row.get(
							'departureAirportCandidatesCount' ),
						'arrival_airport_candidates_count': row.get(
							'arrivalAirportCandidatesCount' ), } )
			
			self.result = { 'mode': mode, 'count': len( items ), 'items': items, }
			
			return self.result
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'normalize_flights( self, payload: List[ Dict[ str, Any ] ] | None, mode: str ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def normalize_track( self, payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
		"""Shape an OpenSky aircraft track.

		Purpose:
		    Map path array positions to time, coordinates, barometric altitude, heading and ground
		    status, skip non-list entries, and retain track metadata. Return empty items and None
		    metadata for falsey payloads.

		Args:
		    payload (Dict[str, Any] | None): Decoded track object or None.

		Returns:
		    Dict[str, Any]: Mode, aircraft address, callsign, start and end times, count, and
		        normalized track-point dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if not payload:
				self.result = { 'mode': 'track_aircraft', 'icao24': None, 'callsign': None,
						'start_time': None, 'end_time': None, 'count': 0, 'items': [ ], }
				return self.result
			
			path = payload.get( 'path' ) or [ ]
			items: List[ Dict[ str, Any ] ] = [ ]
			
			for row in path:
				if not isinstance( row, list ):
					continue
				
				items.append( { 'time': row[ 0 ] if len( row ) > 0 else None,
						'latitude': row[ 1 ] if len( row ) > 1 else None,
						'longitude': row[ 2 ] if len( row ) > 2 else None,
						'baro_altitude_m': row[ 3 ] if len( row ) > 3 else None,
						'true_track_deg': row[ 4 ] if len( row ) > 4 else None,
						'on_ground': row[ 5 ] if len( row ) > 5 else None, } )
			
			self.result = { 'mode': 'track_aircraft', 'icao24': payload.get( 'icao24' ),
					'callsign': payload.get( 'callsign' ) or payload.get( 'calllsign' ),
					'start_time': payload.get( 'startTime' ), 'end_time': payload.get( 'endTime' ),
					'count': len( items ), 'items': items, }
			
			return self.result
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'normalize_track( self, payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_states( self, icao24: str='', time_value: int=None, lamin: float | None=None,
			lomin: float | None=None, lamax: float | None=None,
			lomax: float | None=None, extended: bool=False ) -> Dict[ str, Any ] | None:
		"""Retrieve OpenSky aircraft state vectors.

		Purpose:
		    Apply optional aircraft address and epoch filters, require all four geographic bounds
		    when any is supplied, submit extended=1 for truthy extended values, request state
		    vectors and normalize the response.

		Args:
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
		        Defaults to an empty string; omit for all aircraft.
		    time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
		        Defaults to None.
		    lamin (float | None): Finite minimum latitude from -90 through 90 degrees; booleans are
		        rejected. Defaults to None; all four bounds must be supplied together or omitted.
		    lomin (float | None): Finite minimum longitude from -180 through 180 degrees; booleans
		        are rejected. Defaults to None; all four bounds must be supplied together or
		        omitted.
		    lamax (float | None): Finite maximum latitude from -90 through 90 degrees, greater than
		        lamin; booleans are rejected. Defaults to None; all four bounds must be supplied
		        together or omitted.
		    lomax (float | None): Finite maximum longitude from -180 through 180 degrees, greater
		        than lomin; booleans are rejected. Defaults to None; all four bounds must be
		        supplied together or omitted.
		    extended (bool): When truthy, submit extended=1. Defaults to False.

		Returns:
		    Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
		        dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'states_bbox'
			self.icao24 = self.validate_icao24( icao24 ) if ( icao24 or '' ).strip( ) else ''
			self.time_value = (
					self.validate_epoch( 'time_value', time_value ) if time_value is not None else
					None)
			throw_if( 'extended', extended )

			self.extended = extended
			
			self.params = { }
			
			if self.time_value is not None:
				self.params[ 'time' ] = self.time_value
			
			if self.icao24:
				self.params[ 'icao24' ] = self.icao24
			
			has_bbox = all( value is not None for value in [ lamin, lomin, lamax, lomax ] )
			partial_bbox = any( value is not None for value in [ lamin, lomin, lamax, lomax ] )
			
			if partial_bbox and not has_bbox:
				raise ValueError( 'lamin, lomin, lamax, and lomax must all be supplied together.' )
			
			if has_bbox:
				self.lamin, self.lomin, self.lamax, self.lomax = self.validate_bbox( lamin=lamin,
					lomin=lomin, lamax=lamax, lomax=lomax )
				self.params[ 'lamin' ] = self.lamin
				self.params[ 'lomin' ] = self.lomin
				self.params[ 'lamax' ] = self.lamax
				self.params[ 'lomax' ] = self.lomax
			
			if self.extended:
				self.params[ 'extended' ] = 1
			
			self.payload = self.request( '/states/all', params=self.params )
			
			return self.normalize_states( self.payload )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = "fetch_states( self, icao24: str='', time_value: int=None, lamin: float | None = None, lomin: float | None = None, lamax: float | None = None, lomax: float | None = None, extended: bool=False ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_flights_aircraft( self, icao24: str, begin: int,
			end: int ) -> Dict[ str, Any ] | None:
		"""Retrieve historical flights for an aircraft.

		Purpose:
		    Validate aircraft address and epoch range, enforce a maximum interval of 172800 seconds,
		    request aircraft flights, and normalize records.

		Args:
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
		    begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
		        are rejected.
		    end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
		        rejected. Interval cannot exceed two days.

		Returns:
		    Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'flights_aircraft'
			self.icao24 = self.validate_icao24( icao24 )
			self.begin, self.end = self.validate_time_range( begin, end )
			if self.end - self.begin > 172800:
				raise ValueError( 'Aircraft flights interval cannot exceed two days.' )
			self.params = { 'icao24': self.icao24, 'begin': self.begin, 'end': self.end, }
			self.payload = self.request( '/flights/aircraft', params=self.params )
			
			return self.normalize_flights( self.payload, self.mode )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'fetch_flights_aircraft( self, icao24: str, begin: int, end: int ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_arrivals_airport( self, airport: str, begin: int,
			end: int ) -> Dict[ str, Any ] | None:
		"""Retrieve historical arrivals at an airport.

		Purpose:
		    Validate airport code and epoch range, enforce a maximum interval of 172800 seconds,
		    request arrivals, and normalize records.

		Args:
		    airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
		    begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
		        are rejected.
		    end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
		        rejected. Interval cannot exceed two days.

		Returns:
		    Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'arrivals_airport'
			self.airport = self.validate_airport( airport )
			self.begin, self.end = self.validate_time_range( begin, end )
			if self.end - self.begin > 172800:
				raise ValueError( 'Airport arrival interval cannot exceed two days.' )
			self.params = { 'airport': self.airport, 'begin': self.begin, 'end': self.end, }
			self.payload = self.request( '/flights/arrival', params=self.params )
			
			return self.normalize_flights( self.payload, self.mode )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'fetch_arrivals_airport( self, airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_departures_airport( self, airport: str, begin: int,
			end: int ) -> Dict[ str, Any ] | None:
		"""Retrieve historical departures from an airport.

		Purpose:
		    Validate airport code and epoch range, request departures, and normalize records. No
		    maximum interval is enforced locally.

		Args:
		    airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
		    begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
		        are rejected.
		    end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
		        rejected.

		Returns:
		    Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'departures_airport'
			self.airport = self.validate_airport( airport )
			self.begin, self.end = self.validate_time_range( begin, end )
			self.params = { 'airport': self.airport, 'begin': self.begin, 'end': self.end, }
			
			self.payload = self.request( '/flights/departure', params=self.params )
			
			return self.normalize_flights( self.payload, self.mode )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'fetch_departures_airport( self, airport: str, begin: int, end: int ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_track_aircraft( self, icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None:
		"""Retrieve an aircraft track.

		Purpose:
		    Validate the aircraft address and optional epoch, use zero when time_value is None,
		    request the track endpoint, and normalize path records.

		Args:
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
		    time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
		        Defaults to None. None is submitted as zero.

		Returns:
		    Dict[str, Any]: Mode, aircraft address, callsign, start and end times, count, and
		        normalized track-point dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'track_aircraft'
			self.icao24 = self.validate_icao24( icao24 )
			self.time_value = (
				self.validate_epoch( 'time_value', time_value ) if time_value is not None else 0)
			self.params = { 'icao24': self.icao24, 'time': self.time_value, }
			self.payload = self.request( '/tracks/all', params=self.params )
			
			return self.normalize_track( self.payload )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'fetch_track_aircraft( self, icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='states_bbox', icao24: str='', airport: str='', begin: int=None,
			end: int=None, time_value: int=None, lamin: float | None=None,
			lomin: float | None=None, lamax: float | None=None,
			lomax: float | None=None, extended: bool=False,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an OpenSky retrieval operation.

		Purpose:
		    Validate and retain the HTTP timeout, validate mode, and delegate to the selected state,
		    flight, airport or track method with applicable arguments.

		Args:
		    mode (str): states_bbox, flights_aircraft, arrivals_airport, departures_airport, or
		        track_aircraft; trimmed and lowercased. Defaults to 'states_bbox'.
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.
		        Defaults to an empty string; required for aircraft flight and track modes.
		    airport (str): Four-character alphanumeric ICAO airport code, trimmed and uppercased.
		        Defaults to an empty string; required for airport modes.
		    begin (int | None): Nonnegative Unix epoch seconds at the beginning of the interval;
		        booleans are rejected. Defaults to None; required for flight and airport modes.
		    end (int | None): Nonnegative Unix epoch seconds strictly greater than begin; booleans
		        are rejected. Defaults to None; required for flight and airport modes.
		    time_value (int | None): Optional nonnegative Unix epoch seconds; booleans are rejected.
		        Defaults to None.
		    lamin (float | None): Finite minimum latitude from -90 through 90 degrees; booleans are
		        rejected. Defaults to None; all four bounds must be supplied together or omitted.
		    lomin (float | None): Finite minimum longitude from -180 through 180 degrees; booleans
		        are rejected. Defaults to None; all four bounds must be supplied together or
		        omitted.
		    lamax (float | None): Finite maximum latitude from -90 through 90 degrees, greater than
		        lamin; booleans are rejected. Defaults to None; all four bounds must be supplied
		        together or omitted.
		    lomax (float | None): Finite maximum longitude from -180 through 180 degrees, greater
		        than lomin; booleans are rejected. Defaults to None; all four bounds must be
		        supplied together or omitted.
		    extended (bool): When truthy, submit extended=1. Defaults to False.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Normalized state, flight, or track result for the selected operation.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			self.mode = self.validate_mode( mode )
			
			if self.mode == 'states_bbox':
				return self.fetch_states( icao24=icao24, time_value=time_value, lamin=lamin,
					lomin=lomin, lamax=lamax, lomax=lomax, extended=extended )
			
			if self.mode == 'flights_aircraft':
				return self.fetch_flights_aircraft( icao24=icao24, begin=begin, end=end )
			
			if self.mode == 'arrivals_airport':
				return self.fetch_arrivals_airport( airport=airport, begin=begin, end=end )
			
			if self.mode == 'departures_airport':
				return self.fetch_departures_airport( airport=airport, begin=begin, end=end )
			
			if self.mode == 'track_aircraft':
				return self.fetch_track_aircraft( icao24=icao24, time_value=time_value )
			
			raise ValueError( "Unsupported mode. Use 'states_bbox', 'flights_aircraft', "
			                  "'arrivals_airport', 'departures_airport', or 'track_aircraft'." )
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = "fetch( self, mode: str='states_bbox', icao24: str='', airport: str='', begin: int = None, end: int=None, time_value: int=None, lamin: float | None = None, lomin: float | None = None, lamax: float | None = None, lomax: float | None = None, extended: bool=False, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a function description with object parameter definitions and required argument
		    names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Parameter-property dictionary.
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
		
		except Error:
			raise
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenSky'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
