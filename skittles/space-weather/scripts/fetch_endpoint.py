"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_endpoint.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_endpoint.py' company='Terry D. Eppler'>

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
    fetch_endpoint.py — SpaceWeather skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import datetime as dt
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

def fetch_endpoint( endpoint: str, start_date: str, end_date: str, time: int=20, location: str='', catalog: str='', notification_type: str='', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
	"""Retrieve a DONKI endpoint response.

	Purpose:
	    Validate the endpoint and paired date interval, add applicable IPS, CMEAnalysis, or
	    notification filters, request JSON, check provider errors, and exclude the API key from
	    returned parameters.

	Args:
	    endpoint (str): CME, CMEAnalysis, GST, IPS, FLR, SEP, MPC, RBE, HSS,
	        WSAEnlilSimulations, or notifications.
	    start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date.
	    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
	    time (int): HTTP request timeout in seconds. Defaults to 20.
	    location (str): Optional IPS location filter. Defaults to an empty string.
	    catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to an empty string.
	    notification_type (str): Optional notifications type filter. Defaults to an empty
	        string.
	    most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
	        True.
	    complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
	    speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
	    half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
	        0.
	    keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.

	Returns:
	    Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
	        array or object.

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
	state.base_url = 'https://api.nasa.gov/DONKI'
	state.api_key = os.getenv( 'NASA_API_KEY' )
	state.url = None
	state.params = { }
	state.mode = 'cme'
	state.start_date = ''
	state.end_date = ''
	state.location = 'ALL'
	state.catalog = 'ALL'
	state.notification_type = 'all'
	state.limit_note = None
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents
	state.most_accurate_only = True
	state.complete_entry_only = True
	state.speed = 0
	state.half_angle = 0
	state.keyword = ''
	state.endpoint = ''
	state.active_key = state.api_key or 'DEMO_KEY'
	try:
		throw_if( 'most_accurate_only', most_accurate_only )
		state.most_accurate_only = most_accurate_only

		throw_if( 'complete_entry_only', complete_entry_only )
		state.complete_entry_only = complete_entry_only

		throw_if( 'endpoint', endpoint )

		throw_if( 'time', time )
		state.timeout = time
		state.endpoint = endpoint
		supported = { 'CME', 'CMEAnalysis', 'GST', 'IPS', 'FLR', 'SEP',
			'MPC', 'RBE', 'HSS', 'WSAEnlilSimulations', 'notifications' }
		if state.endpoint not in supported:
			raise ValueError( 'Unsupported NASA DONKI endpoint.' )
		state.start_date = start_date
		state.end_date = end_date
		if ( state.start_date != '' ) != ( state.end_date != '' ):
			raise ValueError( 'start_date and end_date must be supplied together.' )
		if state.start_date:
			start = dt.datetime.strptime( state.start_date, '%Y-%m-%d' ).date( )
			end = dt.datetime.strptime( state.end_date, '%Y-%m-%d' ).date( )
			if start > end:
				raise ValueError( 'start_date must precede or equal end_date.' )
		# NASA documents DEMO_KEY for limited unauthenticated use.
		state.url = f'{state.base_url}/{state.endpoint}'
		state.params = { 'api_key': state.active_key }
		if state.start_date:
			state.params[ 'startDate' ] = state.start_date
			state.params[ 'endDate' ] = state.end_date
		state.location = location
		state.catalog = catalog
		state.notification_type = notification_type
		if state.endpoint == 'IPS':
			if state.location:
				state.params[ 'location' ] = state.location
			if state.catalog:
				state.params[ 'catalog' ] = state.catalog
		if state.endpoint == 'CMEAnalysis':
			state.speed = speed
			state.half_angle = half_angle
			if state.speed < 0 or not 0 <= state.half_angle <= 180:
				raise ValueError( 'CME speed and half_angle must be nonnegative; half_angle <= 180.' )
			state.params[ 'mostAccurateOnly' ] = str( state.most_accurate_only ).lower( )
			state.params[ 'completeEntryOnly' ] = str( state.complete_entry_only ).lower( )
			state.params[ 'speed' ] = state.speed
			state.params[ 'halfAngle' ] = state.half_angle
			if state.catalog:
				state.params[ 'catalog' ] = state.catalog
			state.keyword = keyword
			if state.keyword:
				state.params[ 'keyword' ] = state.keyword
		if state.endpoint == 'notifications' and state.notification_type:
			state.params[ 'type' ] = state.notification_type
		state.response = requests.get( url=state.url, params=state.params,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )
		state.payload = state.response.json( )
		if not isinstance( state.payload, (list, dict) ):
			raise ValueError( 'NASA DONKI response must be JSON array or object.' )
		if isinstance( state.payload, dict ) and state.payload.get( 'error' ):
			raise ValueError( 'NASA DONKI returned an API error.' )
		state.result = { 'mode': state.mode, 'endpoint': state.endpoint,
			'url': state.url,
			'params': { key: value for key, value in state.params.items( )
				if key != 'api_key' }, 'data': state.payload }
		return state.result
	except Exception as e:
		raise
