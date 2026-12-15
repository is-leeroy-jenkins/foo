"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_close_approaches.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_close_approaches.py' company='Terry D. Eppler'>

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
    fetch_close_approaches.py — NearbyObjects skill tool.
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

def fetch_close_approaches( start_date: str, end_date: str, dist_max: str='10LD', body: str='Earth', sort: str='date', limit: int=20, time: int=20 ) -> Dict[ str, Any ]:
	"""Retrieve small-body close approaches.

	Purpose:
	    Validate dates, record limit, distance expression and sort field, then query cad.api and
	    package its tabular response.

	Args:
	    start_date (str): Start date parsed as YYYY-MM-DD.
	    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
	    dist_max (str): Maximum distance with numeric magnitude and LD, au, AU, km, or KM
	        suffix. Defaults to '10LD'.
	    body (str): Close-approach body filter. Defaults to 'Earth'.
	    sort (str): date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests
	        descending order. Defaults to 'date'.
	    limit (int): Positive requested record count. Defaults to 20.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.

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

		throw_if( 'limit', limit )

		throw_if( 'start_date', start_date )
		throw_if( 'end_date', end_date )
		state.mode = 'close_approaches'
		state.start_date = start_date
		state.end_date = end_date
		state.dist_max = dist_max
		state.body = body
		state.sort = sort
		state.limit = limit
		state.start = dt.datetime.strptime( state.start_date, '%Y-%m-%d' ).date( )
		state.end = dt.datetime.strptime( state.end_date, '%Y-%m-%d' ).date( )
		if state.start > state.end:
			raise ValueError( 'start_date must be on or before end_date.' )
		if state.limit < 1:
			raise ValueError( 'limit must be positive.' )
		if state.sort.lstrip( '-' ) not in ('date', 'dist', 'dist-min',
				'v-inf', 'v-rel', 'h', 'object'):
			raise ValueError( 'Unsupported JPL CAD sort field.' )
		if not re.fullmatch( r'[0-9]+(?:\.[0-9]+)?(?:LD|au|AU|km|KM)',
				state.dist_max ):
			raise ValueError( 'dist_max must contain a supported distance unit.' )
		state.url = f'{state.base_url}/cad.api'
		state.params = { 'date-min': state.start_date, 'date-max': state.end_date,
			'dist-max': state.dist_max, 'body': state.body, 'sort': state.sort,
			'limit': state.limit }
		payload = request( time=time )
		state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
			'count': payload.get( 'count', 0 ), 'fields': payload.get( 'fields', [ ] ),
			'data': payload.get( 'data', [ ] ), 'signature': payload.get( 'signature', { } ) }
		return state.result
	except Exception as e:
		raise
