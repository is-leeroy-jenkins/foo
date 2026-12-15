"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_metadata.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_metadata.py' company='Terry D. Eppler'>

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
    fetch_metadata.py — HealthData skill tool.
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

def fetch_metadata( domain: str, dataset_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve dataset metadata.

	Purpose:
	    Normalize the domain and dataset identifier, construct the metadata endpoint, attach the
	    application token if configured, issue a GET request, and decode JSON.

	Args:
	    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
	        dot is required.
	    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
	        removed.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, response URL, empty query parameters, and decoded metadata.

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
	state.api_key = os.getenv( 'HEALTHDATA_API_KEY' )
	state.base_url = 'https://{domain}/resource/{dataset}.json'
	state.metadata_url = 'https://{domain}/api/views/{dataset}.json'
	state.domain = 'healthdata.gov'
	state.dataset_id = ''
	state.mode = 'rows'
	state.select_clause = ''
	state.where_clause = ''
	state.order_clause = ''
	state.group_clause = ''
	state.limit_value = 25
	state.offset_value = 0
	state.params = { }
	state.payload = [ ]
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }

	if state.api_key:
		state.headers[ 'X-App-Token' ] = state.api_key

	def normalize_domain( domain: str ) -> str:
		"""Normalize a portal domain.

		Purpose:
		    Strip surrounding whitespace, remove HTTP and HTTPS scheme strings and surrounding
		    slashes, then require a nonempty value containing a dot.

		Args:
		    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
		        dot is required.

		Returns:
		    str: Normalized domain string.

		Raises:
		    Exception: Raised when the supplied domain is missing or fails the nonempty and dot checks.
		"""
		try:
			throw_if( 'domain', domain )

			value = domain.strip( )
			value = value.replace( 'https://', '' ).replace( 'http://', '' ).strip( '/' )

			if not value or '.' not in value:
				raise ValueError( 'domain must be a valid HealthData.gov portal domain.' )

			return value

		except Exception as e:
			raise

	def normalize_dataset_id( dataset_id: str ) -> str:
		"""Normalize a dataset identifier.

		Purpose:
		    Strip whitespace, remove .json substrings and surrounding slashes, and reject an empty
		    result.

		Args:
		    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
		        removed.

		Returns:
		    str: Normalized dataset identifier.

		Raises:
		    Exception: Raised when the identifier is missing or becomes empty.
		"""
		try:
			throw_if( 'dataset_id', dataset_id )

			value = dataset_id.strip( )
			value = value.replace( '.json', '' ).strip( '/' )

			if not value:
				raise ValueError( 'dataset_id cannot be empty.' )

			return value

		except Exception as e:
			raise

	try:


		state.mode = 'metadata'
		state.domain = normalize_domain( domain )
		state.dataset_id = normalize_dataset_id( dataset_id )
		throw_if( 'time', time )
		state.timeout = time
		state.url = state.metadata_url.format( domain=state.domain, dataset=state.dataset_id )
		state.params = { }


		if state.api_key:
			state.headers[ 'X-App-Token' ] = state.api_key

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		state.payload = state.response.json( )
		state.result = { 'mode': state.mode, 'url': state.response.url, 'params': state.params,
				'data': state.payload, }

		return state.result

	except Exception as e:
		raise
