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

class HistoricalWeather( Fetcher ):
	"""Open-Meteo historical weather adapter.

	Purpose:
	    Resolve a named location and retrieve daily and hourly historical weather variables for
	    one calendar date through the Open-Meteo archive endpoint.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    agents (Optional[str]): Configured HTTP user-agent.
	    location (Optional[str]): Latest location name supplied for geocoding.
	    latitude (Optional[float]): Current latitude in decimal degrees.
	    longitude (Optional[float]): Current longitude in decimal degrees.
	    timezone (Optional[str]): Resolved or explicitly supplied timezone.
	    target_date (Optional[dt.date]): Calendar date selected for historical retrieval.
	    result_limit (Optional[int]): Requested number of geocoding candidates.
	    geocode_url (Optional[str]): Open-Meteo geocoding endpoint.
	    archive_url (Optional[str]): Open-Meteo historical archive endpoint.
	    temperature_unit (Optional[str]): Temperature unit, initialized to Fahrenheit.
	    windspeed_unit (Optional[str]): Wind speed unit, initialized to knots.
	    precipitation_unit (Optional[str]): Precipitation unit, initialized to inches.
	    geocode_params (Optional[Dict[str, Any]]): Latest geocoding query parameters.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    daily_metrics (Optional[List[str]]): Configured daily weather variable identifiers.
	    hourly_metrics (Optional[List[str]]): Configured hourly weather variable identifiers.
	    url (Optional[str]): Latest endpoint URL or client operation identifier.
	    response (Optional[Response]): Latest HTTP response.
	"""
	geocode_url: Optional[ str ]
	archive_url: Optional[ str ]
	location: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	timezone: Optional[ str ]
	target_date: Optional[ dt.date ]
	daily_metrics: Optional[ List[ str ] ]
	hourly_metrics: Optional[ List[ str ] ]
	windspeed_unit: Optional[ str ]
	temperature_unit: Optional[ str ]
	precipitation_unit: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	geocode_params: Optional[ Dict[ str, Any ] ]
	result_limit: Optional[ int ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure Open-Meteo geocoding and archive endpoints, daily and hourly metric lists,
		    Fahrenheit, knots, inches, and automatic timezone.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.agents = cfg.AGENTS
		self.location = None
		self.latitude = None
		self.longitude = None
		self.timezone = 'auto'
		self.target_date = None
		self.result_limit = 10
		self.geocode_url = 'https://geocoding-api.open-meteo.com/v1/search'
		self.archive_url = 'https://archive-api.open-meteo.com/v1/archive'
		self.temperature_unit = 'fahrenheit'
		self.windspeed_unit = 'kn'
		self.precipitation_unit = 'inch'
		self.geocode_params = None
		self.params = None
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		self.daily_metrics = [ 'weather_code', 'temperature_2m_max', 'temperature_2m_min',
				'apparent_temperature_max', 'apparent_temperature_min', 'sunrise', 'sunset',
				'daylight_duration', 'sunshine_duration', 'precipitation_sum', 'rain_sum',
				'showers_sum', 'snowfall_sum', 'precipitation_hours', 'wind_speed_10m_max',
				'wind_gusts_10m_max', 'wind_direction_10m_dominant' ]
		
		self.hourly_metrics = [ 'temperature_2m', 'relative_humidity_2m', 'apparent_temperature',
				'precipitation', 'rain', 'showers', 'snowfall', 'weather_code', 'cloud_cover',
				'pressure_msl', 'surface_pressure', 'wind_speed_10m', 'wind_direction_10m',
				'wind_gusts_10m' ]
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'geocode_url', 'archive_url', 'location', 'latitude', 'longitude', 'timezone',
				'target_date', 'daily_metrics', 'hourly_metrics', 'windspeed_unit',
				'temperature_unit', 'precipitation_unit', 'params', 'geocode_params',
				'result_limit', 'fetch', 'geocode_location', 'fetch_historical', 'create_schema' ]
	
	def geocode_location( self, location: str, count: int=10 ) -> Dict[ str, Any ] | None:
		"""Resolve a location using Open-Meteo geocoding.

		Purpose:
		    Request location candidates with a fixed twenty-second timeout, validate the response
		    object and results list, retain coordinates and available timezone from the first
		    candidate.

		Args:
		    location (str): Nonblank location name to search.
		    count (int): Positive number of geocoding candidates requested. Defaults to 10.

		Returns:
		    Dict[str, Any] | None: First geocoding record, or None when no candidates are returned.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'location', location )
			self.location = location
			self.result_limit = count
			if self.result_limit < 1:
				raise ValueError( 'count must be positive.' )
			self.geocode_params = { 'name': self.location, 'count': self.result_limit }
			self.url = self.geocode_url
			self.response = requests.get( self.url, params=self.geocode_params,
				headers=self.headers, timeout=20 )
			self.response.raise_for_status( )
			payload = self.response.json( )
			if not isinstance( payload, dict ):
				raise ValueError( 'Open-Meteo geocoding response must be a JSON object.' )
			if payload.get( 'error' ):
				raise ValueError( str( payload.get( 'reason', 'Open-Meteo geocoding failed.' ) ) )
			if not isinstance( payload.get( 'results', [ ] ), list ):
				raise ValueError( 'Open-Meteo geocoding results must be a list.' )
			results = payload.get( 'results', [ ] ) or [ ]
			if not results:
				return None
			
			selected = results[ 0 ]
			self.latitude = selected.get( 'latitude', None )
			self.longitude = selected.get( 'longitude', None )
			resolved_timezone = selected.get( 'timezone', None )
			if resolved_timezone:
				self.timezone = resolved_timezone
			
			return selected
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HistoricalWeather'
			exception.method = 'geocode_location( self, location: str, count: int=10 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_historical( self, lat: float, long: float, date: dt.date,
			zone: str='auto' ) -> Dict[ str, Any ] | None:
		"""Retrieve historical weather for one date.

		Purpose:
		    Validate geographic bounds and the datetime.date input, use its ISO representation as
		    both archive start and end date, and request daily and hourly metrics with a fixed
		    thirty-second timeout.

		Args:
		    lat (float): Finite latitude in decimal degrees, from -90 through 90.
		    long (float): Finite longitude in decimal degrees, from -180 through 180.
		    date (dt.date): Target calendar date.
		    zone (str): Nonblank provider timezone setting. Defaults to 'auto'.

		Returns:
		    Dict[str, Any]: Location, coordinates, timezone, target date, endpoint URL, submitted
		        parameters, and decoded archive data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'lat', lat )
			throw_if( 'long', long )
			throw_if( 'date', date )
			self.latitude = lat
			self.longitude = long
			if (not -90.0 <= self.latitude <= 90.0 or not -180.0 <= self.longitude <= 180.0 or not
			math.isfinite( self.latitude ) or not math.isfinite( self.longitude )):
				raise ValueError( 'Invalid latitude or longitude.' )
			if not isinstance( date, dt.date ):
				raise ValueError( 'date must be a datetime.date instance.' )
			self.target_date = date
			throw_if( 'zone', zone )
			self.timezone = zone
			self.params = { 'latitude': self.latitude, 'longitude': self.longitude,
					'start_date': self.target_date.isoformat( ),
					'end_date': self.target_date.isoformat( ), 'timezone': self.timezone,
					'daily': self.daily_metrics, 'hourly': self.hourly_metrics,
					'temperature_unit': self.temperature_unit,
					'wind_speed_unit': self.windspeed_unit,
					'precipitation_unit': self.precipitation_unit }
			
			self.url = self.archive_url
			self.response = requests.get( self.url, params=self.params, headers=self.headers,
				timeout=30 )
			self.response.raise_for_status( )
			payload = self.response.json( )
			if not isinstance( payload, dict ):
				raise ValueError( 'Open-Meteo response must be a JSON object.' )
			if payload.get( 'error' ):
				raise ValueError( str( payload.get( 'reason', 'Open-Meteo request failed.' ) ) )
			return { 'location': self.location, 'latitude': self.latitude,
					'longitude': self.longitude,
					'timezone': payload.get( 'timezone', self.timezone ),
					'date': self.target_date.isoformat( ), 'url': self.url, 'params': self.params,
					'data': payload }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HistoricalWeather'
			exception.method = "fetch_historical( self, lat: float, long: float, date: dt.date, zone: str='auto' ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, location: str, date: dt.date, zone: str='auto',
			count: int=10 ) -> Dict[ str, Any ] | None:
		"""Retrieve historical weather for a named location.

		Purpose:
		    Resolve the location, return a diagnostic dictionary if no usable coordinates are
		    available, otherwise retrieve the requested date and attach geocoding metadata.

		Args:
		    location (str): Nonblank location name to search.
		    date (dt.date): Target calendar date.
		    zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
		    count (int): Positive number of geocoding candidates requested. Defaults to 10.

		Returns:
		    Dict[str, Any]: Historical response with geocoding metadata, or a diagnostic message and
		        empty data when coordinates cannot be resolved.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'location', location )
			throw_if( 'date', date )
			selected = self.geocode_location( location=location, count=count )
			if not selected:
				return { 'location': location, 'date': date.isoformat( ),
						'message': 'No geocoding results found.', 'data': { } }
			
			lat = selected.get( 'latitude', None )
			long = selected.get( 'longitude', None )
			
			if lat is None or long is None:
				return { 'location': location, 'date': date.isoformat( ),
						'message': 'Geocoding returned no usable coordinates.',
						'geocoding': selected, 'data': { } }
			
			result = self.fetch_historical( lat=lat, long=long, date=date,
				zone=zone ) or { }
			
			result[ 'geocoding' ] = selected
			return result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HistoricalWeather'
			exception.method = "fetch( self, location: str, date: dt.date, zone: str='auto', count: int=10 ) -> Dict[ str, Any ] | None"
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
					'description': f"{description.strip( )} This function uses the {tool.strip( )} "
					               f"service.",
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'HistoricalWeather'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
