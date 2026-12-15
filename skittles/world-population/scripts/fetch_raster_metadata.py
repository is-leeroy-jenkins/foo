"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_raster_metadata.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_raster_metadata.py' company='Terry D. Eppler'>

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
    fetch_raster_metadata.py — WorldPopulation skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import io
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

def fetch_raster_metadata( asset_path: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve content for a relative raster asset path.

	Purpose:
	    Normalize the asset path, append it to the REST base URL, and request JSON or textual
	    metadata.

	Args:
	    asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
	        removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, response URL, submitted parameters, and decoded JSON or textual
	        response dictionary.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://www.worldpop.org/rest'
	state.stac_url = 'https://worldpop.github.io/worldpop-stac'
	state.mode = 'catalog'
	state.query_text = ''
	state.asset_path = ''
	state.page = 1
	state.page_size = 25
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json, text/html, text/plain, */*',
			'User-Agent': state.agents }

	def normalize_asset_path( asset_path: str ) -> str:
		"""Normalize a relative resource path.

		Purpose:
		    Strip surrounding whitespace and leading slashes, then reject an empty result, full HTTP
		    or HTTPS URL, or parent-directory markers.

		Args:
		    asset_path (str): Nonblank relative path; surrounding whitespace and leading slashes are
		        removed. Full lowercase HTTP(S) URLs and parent-directory markers are rejected.

		Returns:
		    str: Accepted normalized relative path.

		Raises:
		    Exception: Raised when the path is missing or fails the path checks.
		"""
		try:
			throw_if( 'asset_path', asset_path )

			value = asset_path.strip( ).lstrip( '/' )

			if not value:
				raise ValueError( "Argument 'asset_path' cannot be empty!" )

			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'asset_path must be a path segment, not a full URL.' )

			if '..' in value:
				raise ValueError( 'asset_path cannot contain parent-directory markers.' )

			return value

		except Exception as e:
			raise

	try:
		state.mode = 'raster_metadata'
		state.asset_path = normalize_asset_path( asset_path )
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.base_url}/{state.asset_path}'
		state.params = { }


		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		content_type = str( state.response.headers.get( 'Content-Type', '' ) ).lower( )

		if 'application/json' in content_type:
			state.payload = state.response.json( )
		else:
			state.payload = { 'text': state.response.text }

		state.result = { 'mode': state.mode, 'url': state.response.url, 'params': state.params,
				'data': state.payload }

		return state.result

	except Exception as e:
		raise
