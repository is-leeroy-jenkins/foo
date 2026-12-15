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

class PurpleAir( Fetcher ):
	"""PurpleAir v1 sensor retrieval adapter.

	Purpose:
	    Retrieve sensor lists within a geographic bounding box or individual sensor details,
	    validate filters and field selection, and package shaped air-quality records and PM2.5
	    summaries.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    api_key (Optional[str]): Provider credential loaded from configuration; sent in
	        X-API-Key.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    sensor_index (Optional[int]): Selected individual sensor index.
	    nwlng (Optional[float]): Northwest bounding longitude.
	    nwlat (Optional[float]): Northwest bounding latitude.
	    selng (Optional[float]): Southeast bounding longitude.
	    selat (Optional[float]): Southeast bounding latitude.
	    location_type (Optional[int]): Requested integer location type.
	    max_age (Optional[int]): Requested nonnegative age filter.
	    modified_since (Optional[int]): Requested nonnegative modification filter.
	    fields (Optional[str]): Normalized comma-separated field selection.
	    params (Optional[Dict[str, Any]]): Latest request parameters or descriptive request
	        metadata.
	    payload (Optional[Any]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	api_key: Optional[ str ]
	mode: Optional[ str ]
	endpoint: Optional[ str ]
	sensor_index: Optional[ int ]
	nwlng: Optional[ float ]
	nwlat: Optional[ float ]
	selng: Optional[ float ]
	selat: Optional[ float ]
	location_type: Optional[ int ]
	max_age: Optional[ int ]
	modified_since: Optional[ int ]
	fields: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured PurpleAir key, configure v1 endpoint and JSON headers, initialize
		    sensors mode, zero-valued filters, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://api.purpleair.com/v1'
		self.api_key = cfg.PURPLEAIR_API_KEY
		self.mode = 'sensors'
		self.endpoint = ''
		self.sensor_index = None
		self.nwlng = None
		self.nwlat = None
		self.selng = None
		self.selat = None
		self.location_type = 0
		self.max_age = 0
		self.modified_since = 0
		self.fields = ''
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
		
		if self.api_key:
			self.headers[ 'X-API-Key' ] = self.api_key
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'api_key', 'mode', 'endpoint', 'sensor_index', 'nwlng', 'nwlat',
				'selng', 'selat', 'location_type', 'max_age', 'modified_since', 'fields', 'params',
				'payload', 'result', 'response', 'url', 'timeout', 'agents', 'headers',
				'validate_mode', 'validate_endpoint', 'validate_sensor_index',
				'validate_longitude', 'validate_latitude', 'validate_bbox',
				'validate_location_type', 'validate_non_negative_integer', 'normalize_fields',
				'shape_sensor_list_rows', 'shape_sensor_detail_rows', 'summarize_rows',
				'package_response', 'request', 'fetch_sensors', 'fetch_sensor', 'fetch',
				'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate the sensor retrieval mode.

		Purpose:
		    Trim and lowercase the mode and accept sensors or sensor.

		Args:
		    mode (str): sensors or sensor; trimmed and lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			
			value = mode.strip( ).lower( )
			allowed = { 'sensors', 'sensor' }
			
			if value not in allowed:
				raise ValueError( "Unsupported PurpleAir mode. Use 'sensors' or 'sensor'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate a PurpleAir relative endpoint.

		Purpose:
		    Trim surrounding whitespace and slashes, reject full URLs and parent-directory markers,
		    and require a supported sensor path.

		Args:
		    endpoint (str): Relative path sensors or sensors/{sensor_index}, with a digit-only
		        index; surrounding whitespace and slashes are removed.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			
			value = endpoint.strip( ).strip( '/' )
			
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'endpoint must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'endpoint cannot contain parent-directory markers.' )
			
			if value != 'sensors' and not re.fullmatch( r'sensors/\d+', value ):
				raise ValueError( "endpoint must be 'sensors' or 'sensors/{sensor_index}'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_sensor_index( self, sensor_index: int ) -> int:
		"""Validate an individual sensor index.

		Purpose:
		    Require a positive integer excluding booleans.

		Args:
		    sensor_index (int): Positive integer sensor index; booleans are rejected.

		Returns:
		    int: Original accepted sensor index.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'sensor_index', sensor_index )
			
			value = sensor_index
			if type( value ) is not int or value < 1:
				raise ValueError( 'sensor_index must be greater than or equal to 1.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_sensor_index( self, sensor_index: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_longitude( self, name: str, value: float ) -> float:
		"""Validate a longitude value.

		Purpose:
		    Reject booleans and nonfinite or out-of-range longitude values.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted longitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			throw_if( name, value )
			
			number = value
			if isinstance( number, bool ) or not math.isfinite( number ) or number < -180.0 or number > 180.0:
				raise ValueError( f'{name} must be between -180 and 180.' )
			
			return number
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_longitude( self, name: str, value: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_latitude( self, name: str, value: float ) -> float:
		"""Validate a latitude value.

		Purpose:
		    Reject booleans and nonfinite or out-of-range latitude values.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted latitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			throw_if( name, value )
			
			number = value
			if isinstance( number, bool ) or not math.isfinite( number ) or number < -90.0 or number > 90.0:
				raise ValueError( f'{name} must be between -90 and 90.' )
			
			return number
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_latitude( self, name: str, value: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_bbox( self, nwlng: float, nwlat: float, selng: float,
			selat: float ) -> Tuple[ float, float, float, float ]:
		"""Validate a northwest/southeast bounding box.

		Purpose:
		    Validate all four coordinates and require west longitude less than east longitude and
		    north latitude greater than south latitude.

		Args:
		    nwlng (float): Finite northwest longitude from -180 through 180 degrees; less than
		        selng; booleans are rejected.
		    nwlat (float): Finite northwest latitude from -90 through 90 degrees; greater than
		        selat; booleans are rejected.
		    selng (float): Finite southeast longitude from -180 through 180 degrees; booleans are
		        rejected.
		    selat (float): Finite southeast latitude from -90 through 90 degrees; booleans are
		        rejected.

		Returns:
		    Tuple[float, float, float, float]: Original accepted northwest longitude, northwest
		        latitude, southeast longitude, and southeast latitude.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			nw_lng = self.validate_longitude( 'nwlng', nwlng )
			nw_lat = self.validate_latitude( 'nwlat', nwlat )
			se_lng = self.validate_longitude( 'selng', selng )
			se_lat = self.validate_latitude( 'selat', selat )
			
			if nw_lng >= se_lng:
				raise ValueError( 'nwlng must be less than selng.' )
			
			if nw_lat <= se_lat:
				raise ValueError( 'nwlat must be greater than selat.' )
			
			return nw_lng, nw_lat, se_lng, se_lat
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_bbox( self, nwlng: float, nwlat: float, selng: float, selat: float ) -> Tuple[ float, float, float, float ]'
			Logger( ).write( exception )
			raise exception
	
	def validate_location_type( self, location_type: int ) -> int:
		"""Validate the location type.

		Purpose:
		    Require an integer equal to zero or one, excluding booleans.

		Args:
		    location_type (int): Integer location type, 0 or 1; booleans are rejected.

		Returns:
		    int: Original accepted location type.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'location_type', location_type )
			
			value = location_type
			if type( value ) is not int or value not in (0, 1):
				raise ValueError( 'location_type must be 0 or 1.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_location_type( self, location_type: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_non_negative_integer( self, name: str, value: int ) -> int:
		"""Validate a nonnegative integer filter.

		Purpose:
		    Require an integer at least zero, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (int): Nonnegative integer filter.

		Returns:
		    int: Original accepted value.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			
			throw_if( name, value )
			
			number = value
			if type( number ) is not int or number < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )
			
			return number
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'validate_non_negative_integer( self, name: str, value: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def normalize_fields( self, fields: str, default_fields: str ) -> str:
		"""Normalize a sensor field selection.

		Purpose:
		    Use default fields when the requested string is blank, trim comma-separated names,
		    discard blank entries, require at least one field, and retain the joined selection.

		Args:
		    fields (str): Requested comma-separated fields, or blank to use defaults.
		    default_fields (str): Nonblank fallback comma-separated fields.

		Returns:
		    str: Normalized comma-separated field selection.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'default_fields', default_fields )
			
			selected = ( fields or '' ).strip( )
			
			if not selected:
				selected = default_fields.strip( )
			
			field_list = [ field.strip( ) for field in selected.split( ',' ) if
					field and field.strip( ) ]
			
			if not field_list:
				raise ValueError( 'At least one PurpleAir field is required.' )
			
			self.fields = ','.join( field_list )
			
			return self.fields
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'normalize_fields( self, fields: str, default_fields: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def shape_sensor_list_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape PurpleAir sensor list records.

		Purpose:
		    Map each array record to provider field names by position, fill missing cells with None,
		    and extract fixed display columns.

		Args:
		    payload (Dict[str, Any]): Decoded provider response object.

		Returns:
		    List[Dict[str, Any]]: Sensor index, name, PM2.5, temperature, humidity, coordinates,
		        last seen, and location type rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			if not isinstance( payload, dict ):
				return rows
			
			fields = payload.get( 'fields', [ ] ) or [ ]
			data = payload.get( 'data', [ ] ) or [ ]
			
			for record in data:
				if not isinstance( record, list ):
					continue
				
				sensor = { fields[ index ]: record[ index ] if index < len( record ) else None for
						index in range( len( fields ) ) }
				
				rows.append( { 'Sensor Index': sensor.get( 'sensor_index', None ),
						'Name': sensor.get( 'name', '' ), 'PM2.5': sensor.get( 'pm2.5', None ),
						'Temperature': sensor.get( 'temperature', None ),
						'Humidity': sensor.get( 'humidity', None ),
						'Latitude': sensor.get( 'latitude', None ),
						'Longitude': sensor.get( 'longitude', None ),
						'Last Seen': sensor.get( 'last_seen', None ),
						'Location Type': sensor.get( 'location_type', None ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'shape_sensor_list_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_sensor_detail_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape an individual sensor record.

		Purpose:
		    Extract the sensor object and fixed detail fields, using the retained sensor index when
		    the response omits it.

		Args:
		    payload (Dict[str, Any]): Decoded provider response object.

		Returns:
		    List[Dict[str, Any]]: One sensor detail row for a dictionary payload, otherwise an empty
		        list.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if not isinstance( payload, dict ):
				return [ ]
			
			sensor = payload.get( 'sensor', { } ) or { }
			
			row = { 'Sensor Index': sensor.get( 'sensor_index', self.sensor_index ),
					'Name': sensor.get( 'name', '' ), 'Model': sensor.get( 'model', '' ),
					'Hardware': sensor.get( 'hardware', '' ),
					'PM2.5 Cf 1 A': sensor.get( 'pm2.5_cf_1_a', None ),
					'PM2.5 Cf 1 B': sensor.get( 'pm2.5_cf_1_b', None ),
					'Temperature': sensor.get( 'temperature', None ),
					'Humidity': sensor.get( 'humidity', None ),
					'Pressure': sensor.get( 'pressure', None ),
					'Latitude': sensor.get( 'latitude', None ),
					'Longitude': sensor.get( 'longitude', None ),
					'Last Seen': sensor.get( 'last_seen', None ),
					'Firmware Version': sensor.get( 'firmware_version', '' ),
					'RSSI': sensor.get( 'rssi', None ) }
			
			return [ row ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'shape_sensor_detail_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped sensor records.

		Purpose:
		    Count rows, retain the first nonempty sensor name or index, and compute maximum finite
		    PM2.5 using the list field or CF 1 A detail field.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_pm25, and first_name.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			max_pm25 = None
			first_name = ''
			
			for row in rows or [ ]:
				if not first_name:
					first_name = str( row.get( 'Name', '' ) or row.get( 'Sensor Index', '' ) or
					                  '' )
				
				pm25_value = row.get( 'PM2.5', None )
				
				if pm25_value is None:
					pm25_value = row.get( 'PM2.5 Cf 1 A', None )
				
				try:
					if pm25_value is not None and str( pm25_value ).strip( ):
						value = float( pm25_value )
						if math.isfinite( value ) and (max_pm25 is None or value > max_pm25):
							max_pm25 = value
				except Exception:
					pass
			
			return { 'count': count, 'max_pm25': max_pm25, 'first_name': first_name }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ],
			params: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Package shaped PurpleAir records.

		Purpose:
		    Combine mode, URL, caller-supplied descriptive parameters, row summary, shaped rows, and
		    raw provider response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.
		    params (Dict[str, Any]): Request metadata to include in the result.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url, 'params': params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ], params: Dict[ str, Any ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a PurpleAir request.

		Purpose:
		    Validate endpoint, optional parameters and timeout, omit None and blank strings, set
		    X-API-Key, issue a GET, and validate list fields/data arrays or an individual sensor
		    object.

		Args:
		    endpoint (str): Relative path sensors or sensors/{sensor_index}, with a digit-only
		        index; surrounding whitespace and slashes are removed.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Endpoint URL, request parameters, and raw decoded response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.endpoint = self.validate_endpoint( endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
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
			
			self.headers[ 'X-API-Key' ] = self.api_key
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ) or self.payload.get( 'error' ) or self.payload.get( 'errors' ):
				raise ValueError( 'PurpleAir returned an invalid or error response.' )
			if self.endpoint == 'sensors':
				if not isinstance( self.payload.get( 'fields' ), list ) or not isinstance( self.payload.get( 'data' ), list ):
					raise ValueError( 'PurpleAir sensor list must contain fields and data arrays.' )
				if any( not isinstance( row, list ) for row in self.payload[ 'data' ] ):
					raise ValueError( 'PurpleAir sensor rows must be arrays.' )
			else:
				if not isinstance( self.payload.get( 'sensor' ), dict ):
					raise ValueError( 'PurpleAir sensor detail must contain a sensor object.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = 'request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_sensors( self, nwlng: float, nwlat: float, selng: float,
			selat: float, location_type: int=0, max_age: int=0, modified_since: int=0,
			fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve sensors within a geographic bounding box.

		Purpose:
		    Validate bounding coordinates and integer filters, normalize requested fields, request
		    sensors, and shape the returned array records.

		Args:
		    nwlng (float): Finite northwest longitude from -180 through 180 degrees; less than
		        selng; booleans are rejected.
		    nwlat (float): Finite northwest latitude from -90 through 90 degrees; greater than
		        selat; booleans are rejected.
		    selng (float): Finite southeast longitude from -180 through 180 degrees; booleans are
		        rejected.
		    selat (float): Finite southeast latitude from -90 through 90 degrees; booleans are
		        rejected.
		    location_type (int): Integer location type, 0 or 1; booleans are rejected. Defaults to
		        0.
		    max_age (int): Nonnegative integer age filter passed to PurpleAir. Defaults to 0.
		    modified_since (int): Nonnegative integer modification filter passed to PurpleAir.
		        Defaults to 0.
		    fields (str): Comma-separated field selection; blank uses operation-specific defaults.
		        Defaults to an empty string.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			default_fields = ('name,pm2.5,temperature,humidity,latitude,longitude,last_seen,'
			                  'location_type')
			
			self.mode = 'sensors'
			self.nwlng, self.nwlat, self.selng, self.selat = self.validate_bbox( nwlng=nwlng,
				nwlat=nwlat, selng=selng, selat=selat )
			self.location_type = self.validate_location_type( location_type )
			self.max_age = self.validate_non_negative_integer( 'max_age', max_age )
			self.modified_since = self.validate_non_negative_integer( 'modified_since',
				modified_since )
			self.fields = self.normalize_fields( fields=fields, default_fields=default_fields )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='sensors', params={ 'fields': self.fields,
					'location_type': self.location_type, 'nwlng': self.nwlng, 'nwlat': self.nwlat,
					'selng': self.selng, 'selat': self.selat, 'max_age': self.max_age,
					'modified_since': self.modified_since }, time=self.timeout )
			
			rows = self.shape_sensor_list_rows( self.payload )
			
			return self.package_response( rows=rows, params=self.params )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = "fetch_sensors( self, nwlng: float, nwlat: float, selng: float, selat: float, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_sensor( self, sensor_index: int, fields: str='',
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve an individual PurpleAir sensor.

		Purpose:
		    Validate sensor index, normalize fields, request its endpoint, and shape detail
		    metadata.

		Args:
		    sensor_index (int): Positive integer sensor index; booleans are rejected.
		    fields (str): Comma-separated field selection; blank uses operation-specific defaults.
		        Defaults to an empty string.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			default_fields = ('name,model,hardware,pm2.5_cf_1_a,pm2.5_cf_1_b,temperature,'
			                  'humidity,pressure,latitude,longitude,last_seen,firmware_version,'
			                  'rssi')
			
			self.mode = 'sensor'
			self.sensor_index = self.validate_sensor_index( sensor_index )
			self.fields = self.normalize_fields( fields=fields, default_fields=default_fields )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint=f'sensors/{self.sensor_index}', params={
					'fields': self.fields }, time=self.timeout )
			
			rows = self.shape_sensor_detail_rows( self.payload )
			
			return self.package_response( rows=rows, params={ 'sensor_index': self.sensor_index,
					'fields': self.fields } )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = "fetch_sensor( self, sensor_index: int, fields: str='', time: int=20 ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='sensors', sensor_index: int=None, nwlng: float | None=None,
			nwlat: float | None=None, selng: float | None=None,
			selat: float | None=None, location_type: int=0, max_age: int=0,
			modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a PurpleAir retrieval operation.

		Purpose:
		    Validate mode and require four bounding coordinates for sensors mode or an index for
		    sensor mode.

		Args:
		    mode (str): sensors or sensor; trimmed and lowercased. Defaults to 'sensors'.
		    sensor_index (int | None): Positive integer sensor index; booleans are rejected.
		        Defaults to None; required in sensor mode.
		    nwlng (float | None): Finite northwest longitude from -180 through 180 degrees; less
		        than selng; booleans are rejected. Defaults to None; required in sensors mode.
		    nwlat (float | None): Finite northwest latitude from -90 through 90 degrees; greater
		        than selat; booleans are rejected. Defaults to None; required in sensors mode.
		    selng (float | None): Finite southeast longitude from -180 through 180 degrees; booleans
		        are rejected. Defaults to None; required in sensors mode.
		    selat (float | None): Finite southeast latitude from -90 through 90 degrees; booleans
		        are rejected. Defaults to None; required in sensors mode.
		    location_type (int): Integer location type, 0 or 1; booleans are rejected. Defaults to
		        0.
		    max_age (int): Nonnegative integer age filter passed to PurpleAir. Defaults to 0.
		    modified_since (int): Nonnegative integer modification filter passed to PurpleAir.
		        Defaults to 0.
		    fields (str): Comma-separated field selection; blank uses operation-specific defaults.
		        Defaults to an empty string.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = self.validate_mode( mode )
			
			if self.mode == 'sensors':
				throw_if( 'nwlng', nwlng )
				throw_if( 'nwlat', nwlat )
				throw_if( 'selng', selng )
				throw_if( 'selat', selat )
				self.nwlng = nwlng
				self.nwlat = nwlat
				self.selng = selng
				self.selat = selat
				self.location_type = location_type
				self.max_age = max_age
				self.modified_since = modified_since
				self.fields = fields

				throw_if( 'time', time )
				self.timeout = time
				return self.fetch_sensors( nwlng=self.nwlng, nwlat=self.nwlat,
					selng=self.selng, selat=self.selat, location_type=self.location_type,
					max_age=self.max_age, modified_since=self.modified_since,
					fields=self.fields, time=self.timeout )
			if self.mode == 'sensor':
				throw_if( 'sensor_index', sensor_index )
				self.sensor_index = sensor_index
				self.fields = fields
				self.timeout = time
				return self.fetch_sensor( sensor_index=self.sensor_index,
					fields=self.fields, time=self.timeout )
			
			raise ValueError( "Unsupported PurpleAir mode. Use 'sensors' or 'sensor'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'PurpleAir'
			exception.method = "fetch( self, mode: str='sensors', sensor_index: int=None, nwlng: float | None = None, nwlat: float | None = None, selng: float | None = None, selat: float | None = None, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None"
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
		    parameters (dict): Nonempty parameter-property dictionary.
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
			exception.cause = 'PurpleAir'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
