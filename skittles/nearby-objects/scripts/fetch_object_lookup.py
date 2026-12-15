"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_object_lookup.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_object_lookup.py' company='Terry D. Eppler'>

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
    fetch_object_lookup.py — NearbyObjects skill tool.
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

def fetch_object_lookup( query: str, query_type: str='sstr', include_physical: bool = True, include_close_approaches: bool=True, ca_body: str='Earth', include_discovery: bool = True, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve small-body object details.

	Purpose:
	    Validate the search selector, assemble optional physical, close-approach and discovery
	    flags, and query sbdb.api.

	Args:
	    query (str): Nonblank object search value.
	    query_type (str): Search selector: sstr, spk, or des. Defaults to 'sstr'.
	    include_physical (bool): Include physical parameters. Defaults to True.
	    include_close_approaches (bool): Include close-approach data. Defaults to True.
	    ca_body (str): Body filter for included close approaches. Defaults to 'Earth'.
	    include_discovery (bool): Include discovery data. Defaults to True.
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
		throw_if( 'include_physical', include_physical )

		throw_if( 'include_close_approaches', include_close_approaches )

		throw_if( 'include_discovery', include_discovery )

		throw_if( 'query', query )
		state.mode = 'object_lookup'
		state.query = query
		throw_if( 'query_type', query_type )
		state.query_type = query_type
		if state.query_type not in ('sstr', 'spk', 'des'):
			raise ValueError( 'query_type must be sstr, spk, or des.' )
		state.include_physical = include_physical
		state.include_close_approaches = include_close_approaches
		state.include_discovery = include_discovery
		state.ca_body = ca_body
		state.url = f'{state.base_url}/sbdb.api'
		state.params = { state.query_type: state.query,
			'phys-par': '1' if state.include_physical else '0',
			'ca-data': '1' if state.include_close_approaches else '0',
			'discovery': '1' if state.include_discovery else '0' }
		if state.include_close_approaches and state.ca_body:
			state.params[ 'ca-body' ] = state.ca_body
		payload = request( time=time )
		state.result = { 'mode': state.mode, 'url': state.url,
			'params': state.params, 'data': payload }
		return state.result
	except Exception as e:
		raise
