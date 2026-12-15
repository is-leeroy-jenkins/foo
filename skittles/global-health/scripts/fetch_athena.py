"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_athena.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_athena.py' company='Terry D. Eppler'>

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
    fetch_athena.py — GlobalHealthData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_athena( query_path: str, fmt: str='json', time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve GHO API data using a relative path.

	Purpose:
	    Normalize the query path, attach the requested $format parameter and configured key
	    header when present, and issue a GET request. Decode JSON for application/json
	    responses; otherwise retain response text.

	Args:
	    query_path (str): Nonblank relative query path; leading slashes and surrounding
	        whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
	        rejected.
	    fmt (str): Nonblank provider output format passed as $format. Defaults to 'json'.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or a text
	        dictionary.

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
	state.api_key = os.getenv( 'WHO_API_KEY' )
	state.base_url = 'https://www.who.int/data/gho'
	state.athena_base_url = 'https://ghoapi.azureedge.net/api'
	state.mode = 'indicator_registry'
	state.query_path = ''
	state.fmt = 'json'
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }

	if state.api_key:
		state.headers[ 'X-API-Key' ] = state.api_key

	def normalize_query_path( query_path: str ) -> str:
		"""Normalize a relative GHO query path.

		Purpose:
		    Trim whitespace and leading slashes, then reject empty paths, full HTTP or HTTPS URLs,
		    and any parent-directory markers.

		Args:
		    query_path (str): Nonblank relative query path; leading slashes and surrounding
		        whitespace are stripped. Full HTTP(S) URLs and parent-directory markers are
		        rejected.

		Returns:
		    str: Accepted normalized relative query path.

		Raises:
		    Exception: Raised when the path is missing or fails the path checks.
		"""
		try:
			throw_if( 'query_path', query_path )

			value = query_path.strip( ).lstrip( '/' )

			if not value:
				raise ValueError( "Argument 'query_path' cannot be empty!" )

			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'query_path must be a path segment, not a full URL.' )

			if '..' in value:
				raise ValueError( 'query_path cannot contain parent-directory markers.' )

			return value

		except Exception as e:
			raise

	try:
		state.mode = 'athena'
		state.query_path = normalize_query_path( query_path )
		throw_if( 'fmt', fmt )
		state.fmt = fmt
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.athena_base_url}/{state.query_path}'
		state.params = { }


		if state.fmt:
			state.params[ '$format' ] = state.fmt

		if state.api_key:
			state.headers[ 'X-API-Key' ] = state.api_key

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		content_type = str( state.response.headers.get( 'Content-Type', '' ) ).lower( )

		if 'application/json' in content_type:
			state.payload = state.response.json( )
		else:
			state.payload = { 'text': state.response.text, }

		state.result = { 'mode': state.mode, 'url': state.response.url, 'params': state.params,
				'data': state.payload, }

		return state.result

	except Exception as e:
		raise
