"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_celnav.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_celnav.py' company='Terry D. Eppler'>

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
    fetch_celnav.py — NavalObservatory skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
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

def fetch_celnav( date_value: str, time_value: str, latitude: float, longitude: float, location_label: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when input validation, provider retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.headers = { }
	state.base_url = 'https://aa.usno.navy.mil/api'
	state.url = None
	state.params = { }
	state.date_value = ''
	state.time_value = ''
	state.latitude = 38.9072
	state.longitude = -77.0369
	state.location_label = ''
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	def validate_date( date_value: str ) -> str:
		"""Validate an observation date.

		Purpose:
		    Parse the supplied date and enforce the supported year range of 1800 through 2050.

		Args:
		    date_value (str): Observation date parsed as YYYY-MM-DD, with year 1800 through 2050.

		Returns:
		    str: Original date string after validation.

		Raises:
		    Exception: Raised when the date is missing, invalid, or outside the supported year range.
		"""
		try:
			throw_if( 'date_value', date_value )
			calendar_date = dt.datetime.strptime( date_value, '%Y-%m-%d' )
			if calendar_date.year < 1800 or calendar_date.year > 2050:
				raise ValueError( 'Celestial navigation dates must be between 1800 and 2050.' )
			return date_value
		except Exception as e:
			raise

	def validate_time( time_value: str ) -> str:
		"""Validate an observation time.

		Purpose:
		    Match a 24-hour time with optional seconds and one to six fractional second digits.

		Args:
		    time_value (str): Observation time in UTC, formatted HH:MM or HH:MM:SS with optional one
		        to six fractional second digits.

		Returns:
		    str: Original time string after validation.

		Raises:
		    Exception: Raised when the time is missing or does not match the accepted format.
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
			raise

	def validate_coordinates( latitude: float, longitude: float ) -> tuple[ float, float ]:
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
		    Exception: Raised when either coordinate is missing, nonfinite, or outside its geographic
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
			raise

	try:
		throw_if( 'time', time )
		state.timeout = time
		state.date_value = validate_date( date_value )
		state.time_value = validate_time( time_value )
		state.latitude, state.longitude = validate_coordinates( latitude=latitude,
			longitude=longitude )
		state.location_label = location_label
		state.url = f'{state.base_url}/celnav'
		state.params = { 'date': state.date_value, 'time': state.time_value,
		                'coords': f'{state.latitude},{state.longitude}' }

		state.response = requests.get( url=state.url, params=state.params,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )
		state.payload = state.response.json( )
		if not isinstance( state.payload, dict ):
			raise ValueError( 'USNO celestial navigation response must be a JSON object.' )

		if state.payload.get( 'error' ):
			raise ValueError( f"USNO celestial navigation error: {state.payload[ 'error' ]}" )

		state.result = { 'mode': 'celnav', 'url': state.url, 'params': state.params,
			'location_label': state.location_label, 'data': state.payload }
		return state.result
	except Exception as e:
		raise
