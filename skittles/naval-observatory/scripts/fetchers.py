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

class NavalObservatory( Fetcher ):
	"""U.S. Naval Observatory celestial-navigation adapter.

	Purpose:
	    Validate the observation date, time, and geographic coordinates, retrieve
	    celestial-navigation data, and package the provider response with the submitted parameters.

	Attributes:
	    base_url (Optional[str]): Base USNO API URL.
	    url (Optional[str]): Latest celestial-navigation endpoint URL.
	    params (Optional[Dict[str, Any]]): Submitted date, time, and coordinate parameters.
	    date_value (Optional[str]): Validated observation date.
	    time_value (Optional[str]): Validated observation time.
	    latitude (Optional[float]): Observation latitude in decimal degrees.
	    longitude (Optional[float]): Observation longitude in decimal degrees.
	    location_label (Optional[str]): Descriptive location label included in the result.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Dict[str, Any]): Decoded celestial-navigation JSON object assigned after
	        retrieval.
	    result (Optional[Dict[str, Any]]): Packaged celestial-navigation response.
	"""
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	date_value: Optional[ str ]
	time_value: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	location_label: Optional[ str ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize celestial-navigation state.

		Purpose:
		    Configure the USNO API base URL and user-agent, initialize date and time placeholders, and
		    set the initial coordinates to 38.9072 latitude and -77.0369 longitude.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.base_url = 'https://aa.usno.navy.mil/api'
		self.url = None
		self.params = { }
		self.date_value = ''
		self.time_value = ''
		self.latitude = 38.9072
		self.longitude = -77.0369
		self.location_label = ''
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
		return [ 'base_url', 'url', 'params', 'date_value', 'time_value', 'latitude', 'longitude',
				'location_label', 'fetch_celnav', 'fetch', 'create_schema' ]
	
	def validate_date( self, date_value: str ) -> str:
		"""Validate an observation date.

		Purpose:
		    Parse the supplied date and enforce the supported year range of 1800 through 2050.

		Args:
		    date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.

		Returns:
		    str: Original date string after validation.

		Raises:
		    Error: Raised when the date is missing, invalid, or outside the supported year range.
		"""
		try:
			throw_if( 'date_value', date_value )
			calendar_date = dt.datetime.strptime( date_value, '%Y-%m-%d' )
			if calendar_date.year < 1800 or calendar_date.year > 2050:
				raise ValueError( 'Celestial navigation dates must be between 1800 and 2050.' )
			return date_value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = 'validate_date( self, date_value: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_time( self, time_value: str ) -> str:
		"""Validate an observation time.

		Purpose:
		    Match a 24-hour time with optional seconds and one to six fractional second digits.

		Args:
		    time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
		        to six fractional second digits.

		Returns:
		    str: Original time string after validation.

		Raises:
		    Error: Raised when the time is missing or does not match the accepted format.
		"""
		try:
			throw_if( 'time_value', time_value )
			pattern = (r'^(?:[01]\d|2[0-3]):[0-5]\d'
			           r'(?:'
			           r':[0-5]\d(?:\.\d{1,6})?'
			           r')?$')
			
			if not re.fullmatch( pattern, time_value ):
				raise ValueError( "Invalid time format. Use HH:MM, HH:MM:SS, or HH:MM:SS.S" )
			
			return time_value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = 'validate_time( self, time_value: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_coordinates( self, latitude: float,
			longitude: float ) -> tuple[ float, float ]:
		"""Validate geographic coordinates.

		Purpose:
		    Check that latitude and longitude are finite and within their respective geographic
		    bounds.

		Args:
		    latitude (float): Finite latitude in decimal degrees, from -90 through 90.
		    longitude (float): Finite longitude in decimal degrees, from -180 through 180.

		Returns:
		    tuple[float, float]: Original latitude and longitude values in that order.

		Raises:
		    Error: Raised when either coordinate is missing, nonfinite, or outside its geographic
		        bounds.
		"""
		try:
			throw_if( 'latitude', latitude )
			throw_if( 'longitude', longitude )
			lat = latitude
			lon = longitude
			if not math.isfinite( lat ) or not -90.0 <= lat <= 90.0:
				raise ValueError( 'Latitude must be between -90 and 90 and finite.' )
			if not math.isfinite( lon ) or not -180.0 <= lon <= 180.0:
				raise ValueError( 'Longitude must be between -180 and 180 and finite.' )
			return lat, lon
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = 'validate_coordinates( self, latitude: float, longitude: float ) -> tuple[ float, float ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_celnav( self, date_value: str, time_value: str,
			latitude: float, longitude: float,
			location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve celestial-navigation data.

		Purpose:
		    Validate observation inputs, send the date, time, and coordinate pair to the USNO celnav
		    endpoint, check HTTP status and provider errors, and package the JSON object.

		Args:
		    date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.
		    time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
		        to six fractional second digits.
		    latitude (float): Finite latitude in decimal degrees, from -90 through 90.
		    longitude (float): Finite longitude in decimal degrees, from -180 through 180.
		    location_label (str): Optional descriptive location label retained in the result. Defaults
		        to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, location label, and decoded
		        celestial-navigation data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'time', time )
			self.timeout = time
			self.date_value = self.validate_date( date_value )
			self.time_value = self.validate_time( time_value )
			self.latitude, self.longitude = self.validate_coordinates( latitude=latitude,
				longitude=longitude )
			self.location_label = location_label
			self.url = f'{self.base_url}/celnav'
			self.params = { 'date': self.date_value, 'time': self.time_value,
			                'coords': f'{self.latitude},{self.longitude}' }
			
			self.response = requests.get( url=self.url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'USNO celestial navigation response must be a JSON object.' )

			if self.payload.get( 'error' ):
				raise ValueError( f"USNO celestial navigation error: {self.payload[ 'error' ]}" )

			self.result = { 'mode': 'celnav', 'url': self.url, 'params': self.params,
				'location_label': self.location_label, 'data': self.payload }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = "fetch_celnav( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='celnav', date_value: str='', time_value: str='',
			latitude: float=0.0, longitude: float=0.0,
			location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a celestial-navigation request.

		Purpose:
		    Normalize the mode to lowercase and delegate to fetch_celnav. Reject modes other than
		    celnav.

		Args:
		    mode (str): Retrieval mode. Defaults to 'celnav'; a blank mode also selects celnav.
		    date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.
		        Defaults to an empty string, which requires replacement for retrieval.
		    time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
		        to six fractional second digits. Defaults to an empty string, which requires
		        replacement for retrieval.
		    latitude (float): Finite latitude in decimal degrees, from -90 through 90. Defaults to
		        0.0.
		    longitude (float): Finite longitude in decimal degrees, from -180 through 180. Defaults to
		        0.0.
		    location_label (str): Optional descriptive location label retained in the result. Defaults
		        to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, location label, and decoded
		        celestial-navigation data.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			active_mode = ( mode or 'celnav' ).strip( ).lower( )
			if active_mode == 'celnav':
				return self.fetch_celnav( date_value=date_value, time_value=time_value,
					latitude=latitude, longitude=longitude, location_label=location_label,
					time=time )
			
			raise ValueError( 'Unsupported mode.' )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = "fetch( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str,
			parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a celestial-navigation function schema.

		Purpose:
		    Construct a JSON-compatible function schema with a service-qualified description and
		    object parameter definitions.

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
			
			return { 'name': function.strip( ), 'description': (f'{description.strip( )} '
			                                                    f'This function uses the '
			                                                    f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'NavalObservatory'
			exception.method = 'create_schema( self, **args ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
