"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_rows.py' company='Terry D. Eppler'>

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
    fetch_rows.py — HealthData skill tool.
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

def fetch_rows( domain: str, dataset_id: str, select: str='', where: str='', order: str='', group: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve dataset rows.

	Purpose:
	    Normalize endpoint identifiers, validate pagination, assemble optional SoQL clauses,
	    issue a GET request with the configured application token when present, and package the
	    decoded response.

	Args:
	    domain (str): Nonblank portal domain; scheme and surrounding slashes are removed, and a
	        dot is required.
	    dataset_id (str): Nonblank dataset identifier; .json and surrounding slashes are
	        removed.
	    select (str): Optional SoQL selection expression. Defaults to an empty string.
	    where (str): Optional SoQL filtering expression. Defaults to an empty string.
	    order (str): Optional SoQL ordering expression. Defaults to an empty string.
	    group (str): Optional SoQL grouping expression. Defaults to an empty string.
	    limit (int): Requested row limit from 1 through 50000. Defaults to 25.
	    offset (int): Nonnegative row offset. Defaults to 0.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, response URL, submitted parameters, decoded data, and count equal
	        to the list length or zero for non-list payloads.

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

	def validate_limit( limit: int ) -> int:
		"""Validate the requested row limit.

		Purpose:
		    Enforce the inclusive range from 1 through 50000.

		Args:
		    limit (int): Requested row count from 1 through 50000.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Exception: Raised when the limit is missing or outside the range.
		"""
		try:


			throw_if( 'limit', limit )

			if limit < 1 or limit > 50000:
				raise ValueError( 'limit must be between 1 and 50000.' )

			return limit

		except Exception as e:
			raise

	def validate_offset( offset: int ) -> int:
		"""Validate the requested row offset.

		Purpose:
		    Reject missing or negative offsets.

		Args:
		    offset (int): Nonnegative row offset.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Exception: Raised when the offset is missing or negative.
		"""
		try:


			throw_if( 'offset', offset )

			if offset < 0:
				raise ValueError( 'offset must be greater than or equal to 0.' )

			return offset

		except Exception as e:
			raise

	try:


		state.mode = 'rows'
		state.domain = normalize_domain( domain )
		state.dataset_id = normalize_dataset_id( dataset_id )
		state.select_clause = select
		state.where_clause = where
		state.order_clause = order
		state.group_clause = group
		state.limit_value = validate_limit( limit )
		state.offset_value = validate_offset( offset )
		throw_if( 'time', time )
		state.timeout = time


		state.url = state.base_url.format( domain=state.domain, dataset=state.dataset_id )
		state.params = { '$limit': state.limit_value, '$offset': state.offset_value, }

		if state.select_clause:
			state.params[ '$select' ] = state.select_clause

		if state.where_clause:
			state.params[ '$where' ] = state.where_clause

		if state.order_clause:
			state.params[ '$order' ] = state.order_clause

		if state.group_clause:
			state.params[ '$group' ] = state.group_clause

		if state.api_key:
			state.headers[ 'X-App-Token' ] = state.api_key

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		state.payload = state.response.json( )
		state.result = { 'mode': state.mode, 'url': state.response.url, 'params': state.params,
				'count': len( state.payload ) if isinstance( state.payload, list ) else 0,
				'data': state.payload, }

		return state.result

	except Exception as e:
		raise
