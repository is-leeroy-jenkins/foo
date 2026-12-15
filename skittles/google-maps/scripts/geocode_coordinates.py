"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                geocode_coordinates.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='geocode_coordinates.py' company='Terry D. Eppler'>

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
    geocode_coordinates.py — GoogleMaps skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def geocode_coordinates( lat: float, long: float ) -> str | None:
	"""Resolve geographic coordinates to an address.

	Purpose:
	    Submit the latitude and longitude to the Geocoding API and retain the formatted address
	    from the first returned result.

	Args:
	    lat (float): Latitude in decimal degrees.
	    long (float): Longitude in decimal degrees.

	Returns:
	    str: Formatted address from the first result, or an empty string if that result has no
	        formatted address.

	Raises:
	    Exception: Raised when validation, HTTP retrieval, JSON decoding, or address extraction fails,
	        including when no results are returned.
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
		throw_if( 'lat', lat )
		throw_if( 'long', long )
		state.latitude = lat
		state.longitude = long
		state.coordinates = (state.latitude, state.longitude)
		state.url = 'https://maps.googleapis.com/maps/api/geocode/json'
		state.params = { 'latlng': f'{state.latitude},{state.longitude}', 'key': state.api_key }
		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )
		state.payload = state.response.json( )
		results = state.payload.get( 'results', [ ] ) if isinstance( state.payload, dict ) else\
			[ ]

		if not results:
			raise ValueError( 'No address results were returned for the coordinates.' )

		state.address = str( results[ 0 ].get( 'formatted_address', '' ) )
		state.result = state.address
		return state.address
	except Exception as e:
		raise
