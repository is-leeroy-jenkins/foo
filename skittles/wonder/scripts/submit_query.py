"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                submit_query.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='submit_query.py' company='Terry D. Eppler'>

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
    submit_query.py — Wonder skill tool.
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

def submit_query( dataset_id: str, request_xml: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Submit a CDC WONDER XML query.

	Purpose:
	    Validate the dataset and nonblank XML, POST form data with acceptance of data-use
	    restrictions set to true, and retain the raw response text without parsing XML.

	Args:
	    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
	        digits.
	    request_xml (str): Nonblank XML request body supplied by the caller.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Query mode, endpoint URL, dataset identifier and acceptance indicator,
	        and raw response text under data.xml.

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
	state.base_url = 'https://wonder.cdc.gov/controller/datarequest'
	state.mode = 'metadata_template'
	state.dataset_id = 'D76'
	state.request_xml = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/xml, text/xml, text/plain',
			'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': state.agents, }

	def normalize_dataset_id( dataset_id: str ) -> str:
		"""Validate a CDC WONDER dataset identifier.

		Purpose:
		    Require uppercase D followed by one to four digits; preserve the accepted identifier.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits.

		Returns:
		    str: Original accepted dataset identifier.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'dataset_id', dataset_id )

			value = dataset_id

			if not re.fullmatch( r'D\d{1,4}', value ):
				raise ValueError( 'CDC WONDER Dataset ID must use the format D followed by '
				                  'digits, '
				                  'such as D76.' )

			return value

		except Exception as e:
			raise

	try:
		throw_if( 'request_xml', request_xml )


		state.mode = 'query_xml'
		state.dataset_id = normalize_dataset_id( dataset_id )
		state.request_xml = request_xml
		throw_if( 'time', time )
		state.timeout = time
		state.url = f'{state.base_url}/{state.dataset_id}'
		state.params = { 'request_xml': state.request_xml,
				'accept_datause_restrictions': 'true', }


		state.response = requests.post( url=state.url, data=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		state.payload = { 'xml': state.response.text, }
		state.result = { 'mode': state.mode, 'url': state.url,
				'params': { 'dataset_id': state.dataset_id,
						'accept_datause_restrictions': 'true', }, 'data': state.payload, }

		return state.result

	except Exception as e:
		raise
