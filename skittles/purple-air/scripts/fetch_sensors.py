"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_sensors.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_sensors.py' company='Terry D. Eppler'>

	     Foo is a python framework for web scraping information into ML pipelines.
	     Copyright ©  2025  Terry Eppler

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
    fetch_sensors.py — PurpleAir skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import math
import re
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests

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

def fetch_sensors( nwlng: float, nwlat: float, selng: float, selat: float, location_type: int=0, max_age: int=0, modified_since: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://api.purpleair.com/v1'
	state.api_key = os.getenv( 'PURPLEAIR_API_KEY' )
	state.mode = 'sensors'
	state.endpoint = ''
	state.sensor_index = None
	state.nwlng = None
	state.nwlat = None
	state.selng = None
	state.selat = None
	state.location_type = 0
	state.max_age = 0
	state.modified_since = 0
	state.fields = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	if state.api_key:
		state.headers[ 'X-API-Key' ] = state.api_key

	def validate_bbox( nwlng: float, nwlat: float, selng: float, selat: float ) -> Tuple[ float, float, float, float ]:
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
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			nw_lng = validate_longitude( 'nwlng', nwlng )
			nw_lat = validate_latitude( 'nwlat', nwlat )
			se_lng = validate_longitude( 'selng', selng )
			se_lat = validate_latitude( 'selat', selat )

			if nw_lng >= se_lng:
				raise ValueError( 'nwlng must be less than selng.' )

			if nw_lat <= se_lat:
				raise ValueError( 'nwlat must be greater than selat.' )

			return nw_lng, nw_lat, se_lng, se_lat

		except Exception as e:
			raise

	def validate_longitude( name: str, value: float ) -> float:
		"""Validate a longitude value.

		Purpose:
		    Reject booleans and nonfinite or out-of-range longitude values.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted longitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			throw_if( name, value )

			number = value
			if isinstance( number, bool ) or not math.isfinite( number ) or number < -180.0 or number > 180.0:
				raise ValueError( f'{name} must be between -180 and 180.' )

			return number

		except Exception as e:
			raise

	def validate_latitude( name: str, value: float ) -> float:
		"""Validate a latitude value.

		Purpose:
		    Reject booleans and nonfinite or out-of-range latitude values.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted latitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			throw_if( name, value )

			number = value
			if isinstance( number, bool ) or not math.isfinite( number ) or number < -90.0 or number > 90.0:
				raise ValueError( f'{name} must be between -90 and 90.' )

			return number

		except Exception as e:
			raise

	def validate_location_type( location_type: int ) -> int:
		"""Validate the location type.

		Purpose:
		    Require an integer equal to zero or one, excluding booleans.

		Args:
		    location_type (int): Integer location type, 0 or 1; booleans are rejected.

		Returns:
		    int: Original accepted location type.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'location_type', location_type )

			value = location_type
			if type( value ) is not int or value not in (0, 1):
				raise ValueError( 'location_type must be 0 or 1.' )

			return value

		except Exception as e:
			raise

	def validate_non_negative_integer( name: str, value: int ) -> int:
		"""Validate a nonnegative integer filter.

		Purpose:
		    Require an integer at least zero, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (int): Nonnegative integer filter.

		Returns:
		    int: Original accepted value.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )

			throw_if( name, value )

			number = value
			if type( number ) is not int or number < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )

			return number

		except Exception as e:
			raise

	def normalize_fields( fields: str, default_fields: str ) -> str:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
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

			state.fields = ','.join( field_list )

			return state.fields

		except Exception as e:
			raise

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.endpoint = validate_endpoint( endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }


			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.headers[ 'X-API-Key' ] = state.api_key
			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ) or state.payload.get( 'error' ) or state.payload.get( 'errors' ):
				raise ValueError( 'PurpleAir returned an invalid or error response.' )
			if state.endpoint == 'sensors':
				if not isinstance( state.payload.get( 'fields' ), list ) or not isinstance( state.payload.get( 'data' ), list ):
					raise ValueError( 'PurpleAir sensor list must contain fields and data arrays.' )
				if any( not isinstance( row, list ) for row in state.payload[ 'data' ] ):
					raise ValueError( 'PurpleAir sensor rows must be arrays.' )
			else:
				if not isinstance( state.payload.get( 'sensor' ), dict ):
					raise ValueError( 'PurpleAir sensor detail must contain a sensor object.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def shape_sensor_list_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	def package_response( rows: List[ Dict[ str, Any ] ], params: Dict[ str, Any ] ) -> Dict[ str, Any ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped sensor records.

		Purpose:
		    Count rows, retain the first nonempty sensor name or index, and compute maximum finite
		    PM2.5 using the list field or CF 1 A detail field.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_pm25, and first_name.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	try:
		default_fields = ('name,pm2.5,temperature,humidity,latitude,longitude,last_seen,'
		                  'location_type')

		state.mode = 'sensors'
		state.nwlng, state.nwlat, state.selng, state.selat = validate_bbox( nwlng=nwlng,
			nwlat=nwlat, selng=selng, selat=selat )
		state.location_type = validate_location_type( location_type )
		state.max_age = validate_non_negative_integer( 'max_age', max_age )
		state.modified_since = validate_non_negative_integer( 'modified_since',
			modified_since )
		state.fields = normalize_fields( fields=fields, default_fields=default_fields )

		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='sensors', params={ 'fields': state.fields,
				'location_type': state.location_type, 'nwlng': state.nwlng, 'nwlat': state.nwlat,
				'selng': state.selng, 'selat': state.selat, 'max_age': state.max_age,
				'modified_since': state.modified_since }, time=state.timeout )

		rows = shape_sensor_list_rows( state.payload )

		return package_response( rows=rows, params=state.params )

	except Exception as e:
		raise
