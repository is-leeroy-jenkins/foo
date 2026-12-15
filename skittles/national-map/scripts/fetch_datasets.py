"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_datasets.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_datasets.py' company='Terry D. Eppler'>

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
    fetch_datasets.py — USGSTheNationalMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch_datasets( time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve TNMAccess dataset metadata.

	Purpose:
	    Request the datasets endpoint, extract records, shape dataset rows, and package the
	    result.

	Args:
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	        provider data.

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
	state.base_url = 'https://tnmaccess.nationalmap.gov/api/v1'
	state.mode = 'products'
	state.endpoint = None
	state.dataset = ''
	state.query_text = ''
	state.bbox = ''
	state.prod_formats = ''
	state.max_items = 25
	state.offset = 0
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def request( endpoint: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Execute a TNMAccess request.

		Purpose:
		    Validate endpoint and parameter dictionary, omit None and blank strings, issue a GET
		    request, require JSON list or object, and reject reported provider errors.

		Args:
		    endpoint (str): datasets or products.
		    params (Dict[str, Any]): Request parameter dictionary; an empty dictionary is used for
		        dataset retrieval.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			throw_if( 'params', params )

			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			state.endpoint = validate_endpoint( endpoint )
			throw_if( 'time', time )
			state.timeout = time
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }


			for key, value in params.items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, (dict, list) ):
				raise ValueError( 'The National Map returned an invalid JSON payload.' )
			if isinstance( state.payload, dict ) and (state.payload.get( 'error' ) or state.payload.get( 'errors' )):
				raise ValueError( 'The National Map returned an API error.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
		"""Validate a TNMAccess endpoint.

		Purpose:
		    Accept only datasets or products without changing the supplied value.

		Args:
		    endpoint (str): datasets or products.

		Returns:
		    str: Original accepted endpoint.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			value = endpoint
			allowed = { 'datasets', 'products' }

			if value not in allowed:
				raise ValueError( "endpoint must be 'datasets' or 'products'." )

			return value

		except Exception as e:
			raise

	def coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under items, datasets, data,
		    results, or products in a dictionary payload, or wrap a standalone dictionary. Return an
		    empty list for other payloads.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted dictionary records.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			if payload is None:
				return [ ]

			if isinstance( payload, list ):
				return [ item for item in payload if isinstance( item, dict ) ]

			if not isinstance( payload, dict ):
				return [ ]

			for key in [ 'items', 'datasets', 'data', 'results', 'products' ]:
				value = payload.get( key, None )

				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]

			return [ payload ]

		except Exception as e:
			raise

	def shape_dataset_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape dataset metadata records.

		Purpose:
		    Extract dataset identifier, tag, name, category, type, and description using alternate
		    provider field names.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented dataset metadata rows.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ), 'Dataset': (
						item.get( 'sbDatasetTag', None ) or item.get( 'dataset', None ) or
						item.get( 'tag', '' )),
						'Name': (item.get( 'sbDatasetName', None ) or item.get( 'name', '' )),
						'Category': item.get( 'category', '' ), 'Type': item.get( 'type', '' ),
						'Description': (
								item.get( 'description', None ) or item.get( 'summary', '' )) } )

			return rows

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped provider records.

		Purpose:
		    Combine the retained operation and request metadata with row summary statistics, shaped
		    rows, and the raw response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped TNM records.

		Purpose:
		    Count rows and retain the first row's title, name or dataset and its dataset field.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_title, and first_dataset.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_title = ''
			first_dataset = ''

			if rows:
				first_title = str(
					rows[ 0 ].get( 'Title', '' ) or rows[ 0 ].get( 'Name', '' ) or rows[
						0 ].get( 'Dataset', '' ) or '' )
				first_dataset = str( rows[ 0 ].get( 'Dataset', '' ) or '' )

			return { 'count': count, 'first_title': first_title, 'first_dataset': first_dataset }

		except Exception as e:
			raise

	try:


		state.mode = 'datasets'
		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='datasets', params={ }, time=state.timeout )

		records = coalesce_records( state.payload )
		rows = shape_dataset_rows( records )

		return package_response( rows )

	except Exception as e:
		raise
