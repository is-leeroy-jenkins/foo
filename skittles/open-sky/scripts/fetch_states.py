"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_states.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_states.py' company='Terry D. Eppler'>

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
    fetch_states.py — OpenSky skill tool.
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

def fetch_states( icao24: str='', time_value: int=None, lamin: float | None=None, lomin: float | None=None, lamax: float | None=None, lomax: float | None=None, extended: bool=False ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.timeout = 20
	state.base_url = 'https://opensky-network.org/api'
	state.token_url = ('https://auth.opensky-network.org/auth/realms/opensky-network/'
	                  'protocol/openid-connect/token')
	state.client_id = os.getenv( 'OPENSKY_API_CLIENT_ID' )
	state.client_secret = os.getenv( 'OPENSKY_API_CLIENT_SECRET' ) or os.getenv( 'OPENSKY_API_CREDENTIALS' )
	state.access_token = None
	state.mode = 'states_bbox'
	state.endpoint = ''
	state.icao24 = ''
	state.airport = ''
	state.begin = None
	state.end = None
	state.time_value = None
	state.lamin = None
	state.lomin = None
	state.lamax = None
	state.lomax = None
	state.extended = False
	state.params = { }
	state.payload = None
	state.result = { }
	state.response = None
	state.url = None
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }

	def validate_icao24( icao24: str ) -> str:
		"""Validate an aircraft address.

		Purpose:
		    Trim and lowercase the input and require six hexadecimal characters.

		Args:
		    icao24 (str): Six-character hexadecimal aircraft address, trimmed and lowercased.

		Returns:
		    str: Normalized aircraft address.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'icao24', icao24 )
			value = icao24.strip( ).lower( )
			if not re.fullmatch( r'[0-9a-f]{6}', value ):
				raise ValueError( 'icao24 must be a six-character hexadecimal address.' )

			return value

		except Exception as exc:
			raise

	def validate_epoch( name: str, value: Any ) -> int:
		"""Validate a Unix epoch argument.

		Purpose:
		    Require a nonnegative integer, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Nonnegative Unix epoch seconds.

		Returns:
		    int: Original accepted epoch value.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if type( value ) is not int or value < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )

			return value

		except Exception as exc:
			raise

	def validate_bbox( lamin: float, lomin: float, lamax: float, lomax: float ) -> Tuple[ float, float, float, float ]:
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
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			min_lat = validate_latitude( 'lamin', lamin )
			min_lon = validate_longitude( 'lomin', lomin )
			max_lat = validate_latitude( 'lamax', lamax )
			max_lon = validate_longitude( 'lomax', lomax )

			if min_lat >= max_lat:
				raise ValueError( 'lamin must be less than lamax.' )

			if min_lon >= max_lon:
				raise ValueError( 'lomin must be less than lomax.' )

			return min_lat, min_lon, max_lat, max_lon

		except Exception as exc:
			raise

	def validate_latitude( name: str, value: Any ) -> float:
		"""Validate a latitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic latitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted numeric latitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -90.0 or value > 90.0:
				raise ValueError( f'{name} must be between -90 and 90.' )

			return value

		except Exception as exc:
			raise

	def validate_longitude( name: str, value: Any ) -> float:
		"""Validate a longitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic longitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted numeric longitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -180.0 or value > 180.0:
				raise ValueError( f'{name} must be between -180 and 180.' )

			return value

		except Exception as exc:
			raise

	def request( endpoint: str, params: Dict[ str, Any ] | None = None ) -> Any:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.endpoint = validate_endpoint( endpoint )
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			state.headers.pop( 'Authorization', None )
			state.access_token = None
			authenticate( )
			state.url = f'{state.base_url}{state.endpoint}'
			state.params = { }
			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if isinstance( state.payload, dict ) and (state.payload.get( 'error' ) or state.payload.get( 'errors' )):
				raise ValueError( 'OpenSky returned an API error.' )
			if state.endpoint == '/states/all' and (not isinstance( state.payload, dict ) or not isinstance( state.payload.get( 'states' ), (list, type( None )) )):
				raise ValueError( 'OpenSky states response is invalid.' )
			if state.endpoint.startswith( '/flights/' ) and (not isinstance( state.payload, list ) or any( not isinstance( item, dict ) for item in state.payload )):
				raise ValueError( 'OpenSky flights response is invalid.' )
			if state.endpoint == '/tracks/all' and state.payload is not None and (not isinstance( state.payload, dict ) or not isinstance( state.payload.get( 'path', [] ), list )):
				raise ValueError( 'OpenSky track response is invalid.' )
			return state.payload

		except Exception as exc:
			raise

	def validate_endpoint( endpoint: str ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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

		except Exception as exc:
			raise

	def authenticate( ) -> str | None:
		"""Obtain an OpenSky OAuth2 access token.

		Purpose:
		    Return None when either credential is absent; otherwise POST client credentials, check
		    HTTP status, require a JSON object with a truthy access_token, and retain the bearer
		    token and Authorization header.

		Returns:
		    str | None: Access token from the provider, or None when credentials are absent.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if not state.client_id or not state.client_secret:
				return None

			state.response = requests.post( url=state.token_url, data={
					'grant_type': 'client_credentials', 'client_id': state.client_id,
					'client_secret': state.client_secret, }, headers={ 'Accept': 'application/json',
					'User-Agent': state.agents, }, timeout=state.timeout )
			state.response.raise_for_status( )
			token_payload = state.response.json( )
			if not isinstance( token_payload, dict ):
				raise ValueError( 'OpenSky OAuth2 returned invalid JSON.' )
			state.access_token = token_payload.get( 'access_token', None )
			if not state.access_token:
				raise ValueError( 'OpenSky OAuth2 response omitted access_token.' )
			if state.access_token:
				state.headers[ 'Authorization' ] = f'Bearer {state.access_token}'

			return state.access_token

		except Exception as exc:
			raise

	def normalize_states( payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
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

			state.result = { 'mode': 'states_bbox',
					'time': payload.get( 'time', None ) if isinstance( payload, dict ) else None,
					'count': len( items ), 'items': items, }

			return state.result

		except Exception as exc:
			raise

	try:
		state.mode = 'states_bbox'
		state.icao24 = validate_icao24( icao24 ) if ( icao24 or '' ).strip( ) else ''
		state.time_value = (
				validate_epoch( 'time_value', time_value ) if time_value is not None else
				None)
		throw_if( 'extended', extended )

		state.extended = extended

		state.params = { }

		if state.time_value is not None:
			state.params[ 'time' ] = state.time_value

		if state.icao24:
			state.params[ 'icao24' ] = state.icao24

		has_bbox = all( value is not None for value in [ lamin, lomin, lamax, lomax ] )
		partial_bbox = any( value is not None for value in [ lamin, lomin, lamax, lomax ] )

		if partial_bbox and not has_bbox:
			raise ValueError( 'lamin, lomin, lamax, and lomax must all be supplied together.' )

		if has_bbox:
			state.lamin, state.lomin, state.lamax, state.lomax = validate_bbox( lamin=lamin,
				lomin=lomin, lamax=lamax, lomax=lomax )
			state.params[ 'lamin' ] = state.lamin
			state.params[ 'lomin' ] = state.lomin
			state.params[ 'lamax' ] = state.lamax
			state.params[ 'lomax' ] = state.lomax

		if state.extended:
			state.params[ 'extended' ] = 1

		state.payload = request( '/states/all', params=state.params )

		return normalize_states( state.payload )

	except Exception as exc:
		raise
