"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_variables.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_variables.py' company='Terry D. Eppler'>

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
    fetch_variables.py — CensusData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_variables( year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve Census variable metadata.

	Purpose:
	    Validate vintage and dataset path, request variables.json without an API key, and reject
	    non-object or error-bearing JSON.

	Args:
	    year (str): Four-digit Census dataset vintage.
	    dataset (str): Dataset path containing slash-separated segments of letters, digits,
	        underscores, or hyphens.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, parameters excluding the key, and decoded variable metadata.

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
	state.api_key = os.getenv( 'CENSUS_API_KEY' )
	state.base_url = 'https://api.census.gov/data'
	state.year = None
	state.dataset = None
	state.mode = None
	state.fields = [ ]
	state.geography_for = None
	state.geography_in = None
	state.predicates = { }
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }
	try:
		throw_if( 'year', year )
		throw_if( 'dataset', dataset )

		state.mode = 'variables'
		state.year = year
		state.dataset = dataset
		throw_if( 'time', time )
		state.timeout = time
		if not re.fullmatch( r'\d{4}', state.year ):
			raise ValueError( 'year must be a four-digit Census vintage.' )
		if not re.fullmatch( r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*', state.dataset ):
			raise ValueError( 'dataset must contain valid Census dataset path segments.' )
		state.url = f'{state.base_url}/{state.year}/{state.dataset}/variables.json'
		state.params = { }

		# Census metadata does not require an API key.

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )
		state.payload = state.response.json( )
		if not isinstance( state.payload, dict ) or state.payload.get( 'error' ):
			raise ValueError( 'Census variables response must be a valid JSON object.' )
		state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'key' },
				'data': state.payload, }

		return state.result

	except Exception as e:
		raise
