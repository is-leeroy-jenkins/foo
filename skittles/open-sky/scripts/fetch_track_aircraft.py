"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_track_aircraft.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_track_aircraft.py' company='Terry D. Eppler'>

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
    fetch_track_aircraft.py — OpenSky skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_track_aircraft( icao24: str, time_value: int=None ) -> Dict[ str, Any ] | None:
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

	def normalize_track( payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if not payload:
				state.result = { 'mode': 'track_aircraft', 'icao24': None, 'callsign': None,
						'start_time': None, 'end_time': None, 'count': 0, 'items': [ ], }
				return state.result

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

			state.result = { 'mode': 'track_aircraft', 'icao24': payload.get( 'icao24' ),
					'callsign': payload.get( 'callsign' ) or payload.get( 'calllsign' ),
					'start_time': payload.get( 'startTime' ), 'end_time': payload.get( 'endTime' ),
					'count': len( items ), 'items': items, }

			return state.result

		except Exception as exc:
			raise

	try:
		state.mode = 'track_aircraft'
		state.icao24 = validate_icao24( icao24 )
		state.time_value = (
			validate_epoch( 'time_value', time_value ) if time_value is not None else 0)
		state.params = { 'icao24': state.icao24, 'time': state.time_value, }
		state.payload = request( '/tracks/all', params=state.params )

		return normalize_track( state.payload )

	except Exception as exc:
		raise
