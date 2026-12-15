"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_locations.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_locations.py' company='Terry D. Eppler'>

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
    fetch_locations.py — SatelliteCenter skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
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

def fetch_locations( observatories: str, start_time: str, end_time: str, coordinate_systems: str='gse', resolution_factor: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve spacecraft location data.

	Purpose:
	    Validate SSC identifiers, coordinate systems, UTC interval, and resolution factor;
	    construct the REST endpoint and return its decoded response after checking HTTP and
	    provider status.

	Args:
	    observatories (str): Nonblank comma-separated SSC identifiers containing letters, digits,
	        underscores, or hyphens.
	    start_time (str): Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before
	        end_time.
	    end_time (str): Ending UTC timestamp in YYYYMMDDTHHMMSSZ format.
	    coordinate_systems (str): Comma-separated coordinate systems: geo, gm, gse, gsm, sm,
	        geitod, or geij2000. Defaults to 'gse'.
	    resolution_factor (int): Sampling resolution factor of at least 1. Defaults to 1.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Complete decoded SSC spacecraft-location response.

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
	state.ssc = None
	state.url = 'https://sscweb.gsfc.nasa.gov/WS/sscr/2'
	state.params = { }
	state.observatories = [ ]
	state.ground_stations = [ ]
	state.timeout = 20
	state.observatory_ids = ''
	state.start_time = ''
	state.end_time = ''
	state.coordinate_systems = 'gse'
	state.resolution_factor = 1
	state.request_url = ''
	state.headers = { }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'
	try:
		throw_if( 'observatories', observatories )
		throw_if( 'start_time', start_time )
		throw_if( 'end_time', end_time )
		throw_if( 'coordinate_systems', coordinate_systems )
		throw_if( 'resolution_factor', resolution_factor )
		throw_if( 'time', time )
		state.observatory_ids = observatories
		state.start_time = start_time
		state.end_time = end_time
		state.coordinate_systems = coordinate_systems
		state.resolution_factor = resolution_factor
		state.timeout = time
		if state.resolution_factor < 1:
			raise ValueError( 'resolution_factor must be greater than or equal to 1.' )
		if not re.fullmatch( r'[A-Za-z0-9_-]+(?:,[A-Za-z0-9_-]+)*',
				state.observatory_ids ):
			raise ValueError( 'observatories must contain comma-separated SSC identifiers.' )

		supported = { 'geo', 'gm', 'gse', 'gsm', 'sm', 'geitod', 'geij2000' }
		requested = state.coordinate_systems.split( ',' )
		if any( item not in supported for item in requested ):
			raise ValueError( 'Unsupported SSC coordinate system.' )

		pattern = r'\d{8}T\d{6}Z'
		if not re.fullmatch( pattern, state.start_time ) or not re.fullmatch(
				pattern, state.end_time ):
			raise ValueError(
				'SSC location times must use YYYYMMDDTHHMMSSZ (UTC).' )
		start_date = dt.datetime.strptime( state.start_time, '%Y%m%dT%H%M%SZ' )
		end_date = dt.datetime.strptime( state.end_time, '%Y%m%dT%H%M%SZ' )
		if start_date >= end_date:
			raise ValueError( 'start_time must precede end_time.' )

		state.request_url = (f'{state.url}/locations/{state.observatory_ids}/'
			f'{state.start_time},{state.end_time}/{state.coordinate_systems}/')
		state.params = { 'resolutionFactor': state.resolution_factor }
		state.response = requests.get( url=state.request_url, params=state.params,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )
		state.result = state.response.json( )
		if not isinstance( state.result, dict ):
			raise ValueError( 'SSC locations response must be a dictionary.' )
		if state.result.get( 'HttpStatus', 200 ) != 200:
			raise ValueError( state.result.get( 'ErrorMessage',
				state.result.get( 'HttpText', 'SSC locations request failed.' ) ) )
		return state.result
	except Exception as exc:
		raise
