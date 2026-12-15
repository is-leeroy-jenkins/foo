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

class AirNow( Fetcher ):
	"""AirNow observation and forecast retrieval adapter.

	Purpose:
	    Retrieve current air-quality observations or forecasts by ZIP code or geographic
	    coordinates, shape AQI records, and summarize maximum AQI while excluding the API key
	    from returned parameters.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    api_key (Optional[str]): AirNow API key loaded from configuration.
	    mode (Optional[str]): Selected retrieval operation.
	    params (Optional[Dict[str, Any]]): Latest submitted parameters, including API_KEY.
	    payload (Optional[Any]): Latest decoded list of observation or forecast dictionaries.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    zip_code (Optional[str]): Latest five-digit ZIP code.
	    latitude (Optional[float]): Latest search latitude.
	    longitude (Optional[float]): Latest search longitude.
	    date (Optional[str]): Latest forecast date string.
	    distance (Optional[int]): Requested positive integer search distance.
	    response (Optional[Response]): Latest HTTP response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    url (Optional[str]): Latest request URL.
	"""
	base_url: Optional[ str ]
	api_key: Optional[ str ]
	mode: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	timeout: Optional[ int ]
	agents: Optional[ str ]
	endpoint: Optional[ str ]
	zip_code: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	date: Optional[ str ]
	distance: Optional[ int ]
	result: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured AirNow key and user-agent, configure the API base URL and JSON
		    headers, initialize current-zip mode and empty observation state, and set a
		    twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://www.airnowapi.org/aq'
		self.api_key = cfg.AIRNOW_API_KEY
		self.mode = 'current-zip'
		self.params = { }
		self.payload = [ ]
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.endpoint = None
		self.zip_code = None
		self.latitude = None
		self.longitude = None
		self.date = None
		self.distance = None
		self.response = None
		self.result = { }
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'api_key', 'mode', 'params', 'payload', 'timeout', 'agents',
				'endpoint', 'zip_code', 'latitude', 'longitude', 'date', 'distance', 'response',
				'result', 'request', 'shape_rows', 'summarize_rows', 'package_response',
				'fetch_current_zip', 'fetch_current_latlon', 'fetch_forecast_zip',
				'fetch_forecast_latlon', 'fetch', 'create_schema' ]
	
	def request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an AirNow observation or forecast request.

		Purpose:
		    Validate endpoint, positive integer timeout and optional dictionary; omit None and blank
		    strings, attach format and API_KEY, issue a GET request, and require a list of
		    dictionaries.

		Args:
		    endpoint (str): Nonblank relative AirNow API endpoint path.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters excluding API_KEY, and raw record
		        list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			
			self.endpoint = endpoint.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { }
			
			for key, value in (params or { }).items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.params[ 'format' ] = 'application/json'
			self.params[ 'API_KEY' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, list ) or any( not isinstance( item, dict ) for item in self.payload ):
				raise ValueError( 'AirNow returned an invalid observation or forecast payload.' )
			self.result = { 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'API_KEY' }, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def shape_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape AirNow observation or forecast records.

		Purpose:
		    Extract observed date and hour, reporting area, state, coordinates, pollutant, AQI,
		    category name, action day, and discussion.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented air-quality rows.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				category = item.get( 'Category', { } ) or { }
				category_name = category.get( 'Name', '' ) if isinstance( category, dict ) else ''
				
				rows.append( { 'Date Observed': item.get( 'DateObserved', '' ),
						'Hour Observed': item.get( 'HourObserved', '' ),
						'Local Time Zone': item.get( 'LocalTimeZone', '' ),
						'Reporting Area': item.get( 'ReportingArea', '' ),
						'State Code': item.get( 'StateCode', '' ),
						'Latitude': item.get( 'Latitude', None ),
						'Longitude': item.get( 'Longitude', None ),
						'Parameter Name': item.get( 'ParameterName', '' ),
						'AQI': item.get( 'AQI', None ), 'Category': category_name,
						'Action Day': item.get( 'ActionDay', '' ),
						'Discussion': item.get( 'Discussion', '' ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'shape_rows( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize air-quality rows.

		Purpose:
		    Count rows, retain the first nonempty reporting area, and find the maximum convertible
		    AQI with its associated pollutant and category.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_aqi, dominant_parameter, top_category, and reporting_area.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			max_aqi = None
			dominant_parameter = ''
			top_category = ''
			reporting_area = ''
			
			for row in rows or [ ]:
				if not reporting_area and row.get( 'Reporting Area', '' ):
					reporting_area = str( row.get( 'Reporting Area', '' ) )
				
				aqi_value = row.get( 'AQI', None )
				
				try:
					if aqi_value is not None:
						if max_aqi is None or float( aqi_value ) > float( max_aqi ):
							max_aqi = float( aqi_value )
							dominant_parameter = str( row.get( 'Parameter Name', '' ) or '' )
							top_category = str( row.get( 'Category', '' ) or '' )
				
				except Exception:
					pass
			
			return { 'count': count, 'max_aqi': max_aqi, 'dominant_parameter': dominant_parameter,
					'top_category': top_category, 'reporting_area': reporting_area }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self ) -> Dict[ str, Any ]:
		"""Package the latest AirNow records.

		Purpose:
		    Extract raw records from the current result, shape and summarize them, and return
		    request metadata without API_KEY.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			records = self.result.get( 'raw', [ ] ) if isinstance( self.result, dict ) else [ ]
			records = records or [ ]
			rows = self.shape_rows( records )
			
			self.result = { 'mode': self.mode, 'url': self.url,
					'params': { key: value for key, value in self.params.items( ) if key != 'API_KEY' },
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': records }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'package_response( self ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_current_zip( self, zip_code: str, distance: int=25,
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve current observations by ZIP code.

		Purpose:
		    Trim and validate the ZIP code, validate positive integer distance, request current
		    observations, and package the records.

		Args:
		    zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
		    distance (int): Positive integer search distance passed to AirNow; booleans are
		        rejected. Defaults to 25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'zip_code', zip_code )
			throw_if( 'distance', distance )

			
			self.mode = 'current-zip'
			self.zip_code = zip_code.strip( )
			if not re.fullmatch( r'\d{5}', self.zip_code ):
				raise ValueError( 'zip_code must contain exactly five digits.' )
			self.distance = distance
			if type( self.distance ) is not int or self.distance < 1:
				raise ValueError( 'distance must be a positive integer.' )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='observation/zipCode/current/', params={
					'zipCode': self.zip_code, 'distance': self.distance }, time=self.timeout )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'fetch_current_zip( self, zip_code: str, distance: int=25, time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_current_latlon( self, latitude: float, longitude: float, distance: int=25,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve current observations by coordinates.

		Purpose:
		    Validate finite geographic coordinates and positive integer distance, request current
		    observations, and package the records.

		Args:
		    latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
		    longitude (float): Finite longitude from -180 through 180 degrees; booleans are
		        rejected.
		    distance (int): Positive integer search distance passed to AirNow; booleans are
		        rejected. Defaults to 25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'latitude', latitude )
			throw_if( 'longitude', longitude )
			throw_if( 'distance', distance )

			
			self.mode = 'current-latlon'
			self.latitude = latitude
			self.longitude = longitude
			if isinstance( self.latitude, bool ) or not (math.isfinite( self.latitude ) and -90 <= self.latitude <= 90):
				raise ValueError( 'latitude must be finite and between -90 and 90.' )
			if isinstance( self.longitude, bool ) or not (math.isfinite( self.longitude ) and -180 <= self.longitude <= 180):
				raise ValueError( 'longitude must be finite and between -180 and 180.' )
			self.distance = distance
			if type( self.distance ) is not int or self.distance < 1:
				raise ValueError( 'distance must be a positive integer.' )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='observation/latLong/current/', params={
					'latitude': self.latitude, 'longitude': self.longitude,
					'distance': self.distance }, time=self.timeout )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'fetch_current_latlon( self, latitude: float, longitude: float, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_forecast_zip( self, zip_code: str, date: str, distance: int=25,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve forecasts by ZIP code.

		Purpose:
		    Validate ZIP code and positive integer distance, trim the required forecast date,
		    request forecasts, and package the records.

		Args:
		    zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
		    date (str): Nonblank forecast date string, trimmed before submission; no calendar
		        parsing is performed.
		    distance (int): Positive integer search distance passed to AirNow; booleans are
		        rejected. Defaults to 25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'zip_code', zip_code )
			throw_if( 'date', date )
			throw_if( 'distance', distance )

			
			self.mode = 'forecast-zip'
			self.zip_code = zip_code.strip( )
			if not re.fullmatch( r'\d{5}', self.zip_code ):
				raise ValueError( 'zip_code must contain exactly five digits.' )
			self.date = date.strip( )
			self.distance = distance
			if type( self.distance ) is not int or self.distance < 1:
				raise ValueError( 'distance must be a positive integer.' )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='forecast/zipCode/', params={ 'zipCode': self.zip_code,
					'date': self.date, 'distance': self.distance }, time=self.timeout )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'fetch_forecast_zip( self, zip_code: str, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_forecast_latlon( self, latitude: float, longitude: float,
			date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve forecasts by coordinates.

		Purpose:
		    Validate geographic coordinates and positive integer distance, trim the required
		    forecast date, request forecasts, and package the records.

		Args:
		    latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
		    longitude (float): Finite longitude from -180 through 180 degrees; booleans are
		        rejected.
		    date (str): Nonblank forecast date string, trimmed before submission; no calendar
		        parsing is performed.
		    distance (int): Positive integer search distance passed to AirNow; booleans are
		        rejected. Defaults to 25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'latitude', latitude )
			throw_if( 'longitude', longitude )
			throw_if( 'date', date )
			throw_if( 'distance', distance )

			
			self.mode = 'forecast-latlon'
			self.latitude = latitude
			self.longitude = longitude
			if isinstance( self.latitude, bool ) or not (math.isfinite( self.latitude ) and -90 <= self.latitude <= 90):
				raise ValueError( 'latitude must be finite and between -90 and 90.' )
			if isinstance( self.longitude, bool ) or not (math.isfinite( self.longitude ) and -180 <= self.longitude <= 180):
				raise ValueError( 'longitude must be finite and between -180 and 180.' )
			self.date = date.strip( )
			self.distance = distance
			if type( self.distance ) is not int or self.distance < 1:
				raise ValueError( 'distance must be a positive integer.' )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='forecast/latLong/', params={ 'latitude': self.latitude,
					'longitude': self.longitude, 'date': self.date,
					'distance': self.distance }, time=self.timeout )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'fetch_forecast_latlon( self, latitude: float, longitude: float, date: str, distance: int = 25, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='current-zip', zip_code: str='', latitude: float | None=None,
			longitude: float | None=None, date: str='', distance: int=25,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an AirNow retrieval operation.

		Purpose:
		    Normalize the mode to lowercase and select current or forecast retrieval by ZIP code or
		    coordinates.

		Args:
		    mode (str): current-zip, current-latlon, forecast-zip, or forecast-latlon. Defaults to
		        'current-zip'.
		    zip_code (str): ZIP code containing exactly five digits after trimming whitespace.
		        Defaults to an empty string; required in ZIP modes.
		    latitude (float | None): Finite latitude from -90 through 90 degrees; booleans are
		        rejected. Defaults to None; required in coordinate modes.
		    longitude (float | None): Finite longitude from -180 through 180 degrees; booleans are
		        rejected. Defaults to None; required in coordinate modes.
		    date (str): Nonblank forecast date string, trimmed before submission; no calendar
		        parsing is performed. Defaults to an empty string; required in forecast modes.
		    distance (int): Positive integer search distance passed to AirNow; booleans are
		        rejected. Defaults to 25.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Error: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode.strip( ).lower( )
			
			if self.mode == 'current-zip':
				return self.fetch_current_zip( zip_code, distance, time )
			
			if self.mode == 'current-latlon':
				return self.fetch_current_latlon( latitude, longitude, distance, time )
			
			if self.mode == 'forecast-zip':
				return self.fetch_forecast_zip( zip_code, date, distance, time )
			
			if self.mode == 'forecast-latlon':
				return self.fetch_forecast_latlon( latitude, longitude, date, distance, time )
			
			raise ValueError( "Unsupported AirNow mode. Expected 'current-zip', 'current-latlon', "
			                  "'forecast-zip', or 'forecast-latlon'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = "fetch( self, mode: str='current-zip', zip_code: str='', latitude: float | None = None, longitude: float | None = None, date: str='', distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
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
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'AirNow'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
