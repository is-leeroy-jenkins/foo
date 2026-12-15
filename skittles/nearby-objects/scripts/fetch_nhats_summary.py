"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_nhats_summary.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_nhats_summary.py' company='Terry D. Eppler'>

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
    fetch_nhats_summary.py — NearbyObjects skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch_nhats_summary( dv: float=6.0, dur: int=360, stay: int=8, launch: str = '2020-2045', h: float=26.0, occ: int=7, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve human-accessible target summaries.

	Purpose:
	    Validate mission and magnitude filters and orbit condition code, then request NHATS
	    summary data.

	Args:
	    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
	        Defaults to 6.0.
	    dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
	        360.
	    stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
	    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
	        2020-2045. Defaults to '2020-2045'.
	    h (float): Absolute magnitude threshold; accepted whole-number values 16 through 30.
	        Defaults to 26.0.
	    occ (int): Orbit condition code from 0 through 8. Defaults to 7.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

	Raises:
	    Exception: Raised when input validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.headers = { }
	state.base_url = 'https://ssd-api.jpl.nasa.gov'
	state.url = None
	state.params = { }
	state.mode = 'close_approaches'
	state.start_date = ''
	state.end_date = ''
	state.query = ''
	state.dist_max = '10LD'
	state.body = 'Earth'
	state.sort = 'date'
	state.limit = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	def validate_nhats_options( dv: float, dur: int, stay: int, launch: str ) -> None:
		"""Validate NHATS mission filters.

		Purpose:
		    Store the supplied mission filters and check allowed delta-v, duration, stay, and
		    launch-window values.

		Args:
		    dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
		    dur (int): Mission duration in days, 60 through 450 in 30-day increments.
		    stay (int): Stay duration in days: 8, 16, 24, or 32.
		    launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
		        2020-2045.

		Returns:
		    None: Stores validated mission filter state; no value is returned.

		Raises:
		    Exception: Raised when required mission filters are missing or outside the accepted values.
		"""
		try:
			throw_if( 'dv', dv )
			throw_if( 'dur', dur )
			throw_if( 'stay', stay )
			throw_if( 'launch', launch )
			state.dv = dv
			state.dur = dur
			state.stay = stay
			state.launch = launch
			if state.dv not in range( 4, 13 ):
				raise ValueError( 'NHATS dv must be an integer from 4 through 12.' )
			if state.dur not in range( 60, 451, 30 ):
				raise ValueError( 'NHATS dur must be between 60 and 450 in 30-day steps.' )
			if state.stay not in (8, 16, 24, 32):
				raise ValueError( 'NHATS stay must be 8, 16, 24, or 32 days.' )
			if state.launch not in ('2020-2025', '2025-2030', '2030-2035',
					'2035-2040', '2040-2045', '2020-2045'):
				raise ValueError( 'Unsupported NHATS launch window.' )
		except Exception as e:
			raise

	def request( time: int=20 ) -> Dict[ str, Any ]:
		"""Execute the configured endpoint request.

		Purpose:
		    Send an HTTP GET using the retained URL, parameters, and headers, check HTTP status,
		    decode JSON, and reject provider error responses.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Decoded provider JSON object.

		Raises:
		    Exception: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'time', time )
			state.timeout = time
			state.response = requests.get( url=state.url, params=state.params,
				headers=state.headers, timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'JPL SSD response must be a JSON object.' )
			if state.payload.get( 'error' ):
				raise ValueError( f"JPL SSD API error: {state.payload[ 'error' ]}" )
			return state.payload
		except Exception as e:
			raise

	try:
		validate_nhats_options( dv=dv, dur=dur, stay=stay, launch=launch )
		state.h = h
		state.occ = occ
		if state.h not in range( 16, 31 ):
			raise ValueError( 'NHATS h must be an integer from 16 through 30.' )
		if state.occ not in range( 9 ):
			raise ValueError( 'NHATS occ must be between 0 and 8.' )
		state.mode = 'nhats_summary'
		state.url = f'{state.base_url}/nhats.api'
		state.params = { 'dv': state.dv, 'dur': state.dur, 'stay': state.stay,
			'launch': state.launch, 'h': state.h, 'occ': state.occ }
		payload = request( time=time )
		state.result = { 'mode': state.mode, 'url': state.url,
			'params': state.params, 'data': payload }
		return state.result
	except Exception as e:
		raise
