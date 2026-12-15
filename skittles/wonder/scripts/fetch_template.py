"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_template.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_template.py' company='Terry D. Eppler'>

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
    fetch_template.py — Wonder skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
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

def fetch_template( dataset_id: str='D76' ) -> Dict[ str, Any ] | None:
	"""Package a local CDC WONDER request template.

	Purpose:
	    Build the dataset URL, generate the XML template, and package it with notes about POST
	    submission. No metadata is retrieved from the provider.

	Args:
	    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
	        digits. Defaults to 'D76'.

	Returns:
	    Dict[str, Any]: Template mode, endpoint URL, dataset identifier, generated XML, and
	        submission notes.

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

	def build_template( dataset_id: str='D76' ) -> str:
		"""Build a local XML request template.

		Purpose:
		    Validate the dataset identifier and construct XML containing data-use acceptance, B_1,
		    M_1, and totals parameters. No network request is issued.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits. Defaults to 'D76'.

		Returns:
		    str: Generated XML request template.

		Raises:
		    Exception: Raised when dataset validation or template construction fails.
		"""
		try:
			state.dataset_id = normalize_dataset_id( dataset_id )
			state.request_xml = (f'<request>\n'
			                    f'  <request-parameters>\n'
			                    f'    <parameter>\n'
			                    f'      <name>accept_datause_restrictions</name>\n'
			                    f'      <value>true</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>B_1</name>\n'
			                    f'      <value>{state.dataset_id}.V1</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>M_1</name>\n'
			                    f'      <value>{state.dataset_id}.M1</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>O_show_totals</name>\n'
			                    f'      <value>true</value>\n'
			                    f'    </parameter>\n'
			                    f'  </request-parameters>\n'
			                    f'</request>')

			return state.request_xml

		except Exception as e:
			raise

	try:
		state.mode = 'metadata_template'
		state.dataset_id = normalize_dataset_id( dataset_id )
		state.url = f'{state.base_url}/{state.dataset_id}'
		state.params = { 'dataset_id': state.dataset_id }
		state.payload = { 'dataset_id': state.dataset_id,
				'request_xml': build_template( dataset_id=state.dataset_id ),
				'notes': ('CDC WONDER expects POST requests to '
				          'https://wonder.cdc.gov/controller/datarequest/[database ID] '
				          'with a request_xml parameter and acceptance of data-use '
				          'restrictions.'), }
		state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
				'data': state.payload, }

		return state.result

	except Exception as e:
		raise
