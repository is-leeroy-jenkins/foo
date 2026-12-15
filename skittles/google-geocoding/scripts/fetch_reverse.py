"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_reverse.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_reverse.py' company='Terry D. Eppler'>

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
    fetch_reverse.py — GoogleGeocoding skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import math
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

def fetch_reverse( latitude: float, longitude: float, language: str='en', result_type: str='', location_type: str='', time: int=10 ) -> Dict[ str, Any ] | None:
	"""Reverse-geocode geographic coordinates.

	Purpose:
	    Validate finite geographic coordinates, construct the latlng parameter, and attach
	    optional result and location type filters.

	Args:
	    latitude (float): Finite latitude in decimal degrees, from -90 through 90.
	    longitude (float): Finite longitude in decimal degrees, from -180 through 180.
	    language (str): Requested response language. Defaults to 'en'.
	    result_type (str): Optional reverse-geocoding result type filter. Defaults to an empty
	        string.
	    location_type (str): Optional reverse-geocoding location type filter. Defaults to an
	        empty string.
	    time (int): HTTP request timeout in seconds. Defaults to 10.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
	        results list, and raw decoded response.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'GOOGLE_API_KEY' )
	state.url = 'https://maps.googleapis.com/maps/api/geocode/json'
	state.params = { }
	state.mode = 'forward'
	state.query = ''
	state.latitude = None
	state.longitude = None
	state.place_id = ''
	state.language = 'en'
	state.region = ''
	state.result_type = ''
	state.location_type = ''
	state.timeout = 10
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.response = None
	state.payload = { }
	state.result = { }
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def request( params: Dict[ str, Any ], time: int=10 ) -> Dict[ str, Any ] | None:
		"""Execute a Google Geocoding request.

		Purpose:
		    Require a nonempty parameter dictionary, omit None and blank strings, append the
		    configured API key, issue a GET request, and reject non-object JSON or nonempty provider
		    statuses other than OK.

		Args:
		    params (Dict[str, Any]): Nonempty geocoding parameter dictionary.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, parameters excluding the key, provider status,
		        results list, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'params', params )




			throw_if( 'time', time )
			state.timeout = time
			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			state.params = { }

			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.params[ 'key' ] = state.api_key

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )

			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'Google Geocoding returned an invalid response payload.' )
			status = str( state.payload.get( 'status', '' ) or '' ).strip( )
			error_message = str( state.payload.get( 'error_message', '' ) or '' ).strip( )
			if status and status != 'OK':
				detail = f' — {error_message}' if error_message else ''
				raise ValueError( f'Google Geocoding failed: {status}{detail}' )
			state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'key' },
					'status': state.payload.get( 'status', '' ) if isinstance( state.payload,
						dict ) else '',
					'results': state.payload.get( 'results', [ ] ) if isinstance( state.payload,
						dict ) else [ ],
					'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	try:
		throw_if( 'latitude', latitude )
		throw_if( 'longitude', longitude )


		state.mode = 'reverse'
		state.latitude = latitude
		state.longitude = longitude
		if not math.isfinite( state.latitude ) or not math.isfinite( state.longitude ) or not -90 <= state.latitude <= 90 or not -180 <= state.longitude <= 180:
			raise ValueError( 'Latitude or longitude is outside valid geographic bounds.' )
		state.language = language
		state.result_type = result_type
		state.location_type = location_type
		throw_if( 'time', time )
		state.timeout = time
		state.params = { 'latlng': f'{state.latitude},{state.longitude}',
				'language': state.language }

		if state.result_type:
			state.params[ 'result_type' ] = state.result_type

		if state.location_type:
			state.params[ 'location_type' ] = state.location_type

		return request( params=state.params, time=state.timeout )

	except Exception as e:
		raise
