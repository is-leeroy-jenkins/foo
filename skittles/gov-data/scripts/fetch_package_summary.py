"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_package_summary.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_package_summary.py' company='Terry D. Eppler'>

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
    fetch_package_summary.py — GovData skill tool.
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

def fetch_package_summary( package_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a GovInfo package summary.

	Purpose:
	    Request the package summary endpoint by package identifier and package its decoded
	    response.

	Args:
	    package_id (str): Nonblank GovInfo package identifier.
	    time (int): Request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, query parameters (excluding the API key), request payload,
	        and decoded provider data.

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
	state.api_key = os.getenv( 'GOVINFO_API_KEY' )
	state.base_url = 'https://api.govinfo.gov'
	state.url = None
	state.params = { }
	state.payload = { }
	state.result = { }
	state.mode = 'search'
	state.query = ''
	state.page_size = 10
	state.offset_mark = '*'
	state.sort_field = 'score'
	state.sort_order = 'DESC'
	state.package_id = ''
	state.collection = ''
	state.start_date = ''
	state.response = None
	state.headers = { 'Accept': 'application/json', 'Content-Type': 'application/json',
			'User-Agent': 'Mozilla/5.0 (compatible; Skittles/1.0)' }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	try:
		throw_if( 'package_id', package_id )


		state.mode = 'package_summary'
		state.package_id = package_id
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.base_url}/packages/{state.package_id}/summary'
		state.params = { 'api_key': state.api_key }
		state.payload = { }

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'api_key' },
				'payload': state.payload, 'data': state.response.json( ) }

		return state.result

	except Exception as e:
		raise
