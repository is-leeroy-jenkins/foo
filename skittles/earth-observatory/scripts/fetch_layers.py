"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_layers.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_layers.py' company='Terry D. Eppler'>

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
    fetch_layers.py — EarthObservatory skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch_layers( category: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve imagery-layer metadata.

	Purpose:
	    Optionally validate a category identifier, request the layers endpoint, and flatten
	    nested category layer lists or use the top-level layers list.

	Args:
	    category (str): Optional category identifier containing letters, digits, underscores, or
	        hyphens. Defaults to an empty string.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, parameters, category, flattened layer list, title, and
	        description.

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
	state.base_url = 'https://eonet.gsfc.nasa.gov/api/v3'
	state.url = None
	state.timeout = 20
	state.response = None
	state.payload = { }
	state.result = { }
	state.params = { }
	state.mode = 'events'
	state.status = 'open'
	state.category = ''
	state.source = ''
	state.days = 30
	state.limit = 20
	state.start_date = ''
	state.end_date = ''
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
				raise ValueError( 'NASA EONET response must be a JSON object.' )
			if state.payload.get( 'error' ):
				raise ValueError( f"NASA EONET error: {state.payload[ 'error' ]}" )
			return state.payload
		except Exception as exc:
			raise

	try:
		state.mode = 'layers'
		state.category = category
		if state.category and not re.fullmatch( r'[A-Za-z0-9_-]+', state.category ):
			raise ValueError( 'category must be a valid EONET category identifier.' )
		state.url = f'{state.base_url}/layers'
		if state.category:
			state.url = f'{state.url}/{state.category}'
		state.params = { }
		state.payload = request( time=time )
		categories = state.payload.get( 'categories', [ ] )
		if not isinstance( categories, list ):
			raise ValueError( 'NASA EONET layer categories must be a list.' )
		layers = [ ]
		for item in categories:
			if not isinstance( item, dict ) or not isinstance( item.get( 'layers', [ ] ), list ):
				raise ValueError( 'NASA EONET layer category is malformed.' )
			layers.extend( item.get( 'layers', [ ] ) )
		if not categories:
			layers = state.payload.get( 'layers', [ ] )
		if not isinstance( layers, list ):
			raise ValueError( 'NASA EONET layers must be a list.' )
		state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
			'category': state.category, 'layers': layers,
			'title': state.payload.get( 'title', '' ),
			'description': state.payload.get( 'description', '' ) }
		return state.result

	except Exception as e:
		raise
