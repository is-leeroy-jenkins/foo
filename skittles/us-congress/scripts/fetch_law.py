"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_law.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_law.py' company='Terry D. Eppler'>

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
    fetch_law.py — Congress skill tool.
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

def fetch_law( congress: int, law_type: str, law_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an individual law.

	Purpose:
	    Validate the law type and construct the endpoint for the supplied Congress and law
	    number.

	Args:
	    congress (int): Congress number used in the endpoint path.
	    law_type (str): Law type: pub or priv.
	    law_number (int): Law number.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	        decoded provider data.

	Raises:
	    Exception: Raised when argument validation, provider retrieval, or response processing
	        fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'CONGRESS_API_KEY' )
	state.base_url = 'https://api.congress.gov/v3'
	state.url = None
	state.params = { }
	state.payload = { }
	state.result = { }
	state.mode = 'congresses'
	state.congress_number = None
	state.bill_type = ''
	state.bill_number = None
	state.law_type = ''
	state.law_number = None
	state.report_type = ''
	state.report_number = None
	state.offset = 0
	state.limit = 20
	state.sort = 'updateDate+desc'
	state.from_date_time = ''
	state.to_date_time = ''
	state.conference = False
	state.response = None
	state.headers = { 'Accept': 'application/json', 'User-Agent': 'Mozilla/5.0 (compatible; Skittles/1.0)' }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	def normalize_law_type( law_type: str ) -> str:
		"""Validate a law type.

		Purpose:
		    Accept only pub or priv without changing the supplied value.

		Args:
		    law_type (str): Law type: pub or priv.

		Returns:
		    str: Original accepted law type.

		Raises:
		    Exception: Raised when the type is missing or unsupported.
		"""
		try:
			throw_if( 'law_type', law_type )
			value = law_type

			allowed = { 'pub', 'priv' }

			if value not in allowed:
				raise ValueError( "Unsupported law_type. Use 'pub' or 'priv'." )

			return value

		except Exception as e:
			raise

	def request( mode: str, url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a Congress.gov request.

		Purpose:
		    Retain the operation, URL, timeout and parameters; send a GET request, check HTTP
		    status, and package the decoded JSON response.

		Args:
		    mode (str): Nonblank operation label.
		    url (str): Nonblank endpoint URL.
		    params (Dict[str, Any]): Nonempty request parameter dictionary.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
		        decoded provider data.

		Raises:
		    Exception: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			throw_if( 'url', url )
			throw_if( 'params', params )


			state.mode = mode
			state.url = url
			throw_if( 'time', time )
			state.timeout = time
			state.params = params

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'api_key' },
					'data': state.payload }

			return state.result

		except Exception as e:
			raise

	try:
		throw_if( 'us-congress', congress )
		throw_if( 'law_type', law_type )
		throw_if( 'law_number', law_number )

		state.congress_number = congress
		state.law_type = normalize_law_type( law_type )
		state.law_number = law_number
		state.url = (f'{state.base_url}/law/{state.congress_number}/'
		            f'{state.law_type}/{state.law_number}')
		state.params = { 'api_key': state.api_key, 'format': 'json' }

		return request( mode='law_detail', url=state.url, params=state.params, time=time )

	except Exception as e:
		raise
