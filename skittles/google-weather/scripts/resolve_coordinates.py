"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                resolve_coordinates.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='resolve_coordinates.py' company='Terry D. Eppler'>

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
    resolve_coordinates.py — GoogleWeather skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def resolve_coordinates( address: str ) -> Tuple[ float, float ]:
	"""Resolve an address to coordinates.

	Purpose:
	    Delegate forward geocoding to GoogleMaps and retain the resolved geographic coordinates.

	Args:
	    address (str): Nonblank location or address to geocode.

	Returns:
	    Tuple[float, float]: Latitude followed by longitude in decimal degrees.

	Raises:
	    Exception: Raised when validation or geocoding fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'GOOGLE_WEATHER_API_KEY' )
	state.headers = { }
	state.mode = None
	state.url = 'https://weather.googleapis.com/v1'
	state.longitude = 0.0
	state.latitude = 0.0
	state.coordinates = (0.0, 0.0)
	state.address = None
	state.params = { }
	state.response = None
	state.payload = { }
	state.result = { }
	state.timeout = 10
	state.units_system = 'METRIC'
	state.language_code = 'en'
	state.hours = None
	state.days = None
	state.path = None
	state.request_url = ''
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'

	def geocode_address( address: str ) -> Tuple[ float, float ]:
		"""Resolve an address to geographic coordinates.

		Purpose:
		    Submit an address to the Geocoding API, check HTTP and provider status, select the first
		    result, and store its latitude and longitude.

		Args:
		    address (str): Nonblank address or location text.

		Returns:
		    Tuple[float, float]: Latitude followed by longitude in decimal degrees.

		Raises:
		    Exception: Raised when validation, HTTP retrieval, provider status, response structure, or
		        coordinate extraction fails.
		"""
		state = SimpleNamespace( )
		state.timeout = None
		state.headers = None
		state.response = None
		state.url = None
		state.result = None
		state.query = None
		state.api_key = os.getenv( 'GOOGLE_API_KEY' )
		state.headers = { }
		state.params = { }
		state.longitude = None
		state.latitude = None
		state.mode = None
		state.url = None
		state.file_path = None
		state.coordinates = None
		state.address = None
		state.address_lines = [ ]
		state.origin = None
		state.destination = None
		state.directions = { }
		state.response = None
		state.payload = { }
		state.result = None
		state.timeout = 10
		state.num_results = None
		state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
		if 'User-Agent' not in state.headers:
			state.headers[ 'User-Agent' ] = state.agents

		if 'Accept' not in state.headers:
			state.headers[ 'Accept' ] = 'application/json'
		try:
			throw_if( 'address', address )
			state.address = address
			state.url = 'https://maps.googleapis.com/maps/api/geocode/json'
			state.params = { 'address': state.address, 'key': state.api_key }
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
			results = state.payload.get( 'results', [ ] )
			if not results:
				raise ValueError( 'Google Geocoding returned no results for the address.' )

			location = results[ 0 ].get( 'geometry', { } ).get( 'location', { } )
			state.latitude = location[ 'lat' ]
			state.longitude = location[ 'lng' ]
			state.coordinates = (state.latitude, state.longitude)
			state.result = state.coordinates
			return state.coordinates

		except Exception as e:
			raise

	try:
		throw_if( 'address', address )
		state.address = address
		lat, lng = geocode_address( address=state.address )
		state.latitude = lat
		state.longitude = lng
		state.coordinates = (state.latitude, state.longitude)
		return state.coordinates
	except Exception as exc:
		raise
