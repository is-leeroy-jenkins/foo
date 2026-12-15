"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_dataset.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_dataset.py' company='Terry D. Eppler'>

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
    fetch_dataset.py — OpenScience skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response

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

def fetch_dataset( accession: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a dataset by accession.

	Purpose:
	    Validate the accession identifier, build the dataset endpoint, and package the retrieved
	    data.

	Args:
	    accession (str): Nonblank accession containing letters, digits, underscores, or hyphens.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
	        text.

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
	state.base_url = 'https://visualization.osdr.nasa.gov/biodata/api'
	state.url = None
	state.params = { }
	state.query_text = ''
	state.format_value = 'json'
	state.size = 100
	state.endpoint = ''
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents
	state.accession = ''

	def request( time: int=20 ) -> Dict[ str, Any ] | str:
		"""Execute an OSDR request.

		Purpose:
		    Send an HTTP GET using retained URL, parameters and headers, check status, decode the
		    response, and reject JSON objects containing provider errors.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any] | str: Decoded JSON value or response text.

		Raises:
		    Exception: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'time', time )
			state.timeout = time
			state.response = requests.get( url=state.url, params=state.params,
				headers=state.headers, timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = coerce_response( state.response )
			if isinstance( state.payload, dict ) and state.payload.get( 'error' ):
				raise ValueError( f"NASA OSDR API error: {state.payload[ 'error' ]}" )
			return state.payload
		except Exception as e:
			raise

	def coerce_response( response: requests.Response ) -> Dict[ str, Any ] | str:
		"""Decode an OSDR HTTP response.

		Purpose:
		    Decode JSON directly for application/json content; otherwise attempt JSON decoding and
		    fall back to response text.

		Args:
		    response (requests.Response): HTTP response to decode.

		Returns:
		    Dict[str, Any] | str: Decoded JSON value or response text; JSON may also have other
		        JSON-compatible types.

		Raises:
		    Exception: Raised when response processing fails outside the text fallback.
		"""
		try:
			content_type = str( response.headers.get( 'Content-Type', '' ) ).lower( )

			if 'application/json' in content_type:
				return response.json( )

			try:
				return response.json( )
			except Exception:
				return response.text

		except Exception as e:
			raise

	try:
		throw_if( 'accession', accession )
		state.accession = accession
		if not re.fullmatch( r'[A-Za-z0-9_-]+', state.accession ):
			raise ValueError( 'Invalid OSDR dataset accession.' )
		state.endpoint = f'/v2/dataset/{state.accession}/'
		state.url = f'{state.base_url}{state.endpoint}'
		state.params = { }
		state.result = { 'mode': 'dataset', 'url': state.url,
			'params': state.params, 'data': request( time=time ) }
		return state.result
	except Exception as e:
		raise
