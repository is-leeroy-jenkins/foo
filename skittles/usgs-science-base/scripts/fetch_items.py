"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_items.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_items.py' company='Terry D. Eppler'>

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
    fetch_items.py — USGSScienceBase skill tool.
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

def fetch_items( q: str='', max_items: int=25, offset: int=0, fields: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search ScienceBase catalog items.

	Purpose:
	    Validate pagination, request JSON with optional query and fields, extract records, and
	    package shaped item rows.

	Args:
	    q (str): Optional search expression. Defaults to an empty string.
	    max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.
	        Defaults to 25.
	    offset (int): Pagination offset, a multiple of five from 0 through 150000. Defaults to
	        0.
	    fields (str): Optional provider field-selection expression. Defaults to an empty string.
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
	state.base_url = 'https://www.sciencebase.gov/catalog'
	state.mode = 'items'
	state.endpoint = None
	state.item_id = ''
	state.query_text = ''
	state.max_items = 25
	state.offset = 0
	state.fields = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def validate_max_items( max_items: int ) -> int:
		"""Validate the requested maximum record count.

		Purpose:
		    Require a multiple of five from 5 through 1000.

		Args:
		    max_items (int): Requested maximum record count, a multiple of five from 5 through 1000.

		Returns:
		    int: Original accepted record count.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'max_items', max_items )

			if max_items < 5 or max_items > 1000 or max_items % 5 != 0:
				raise ValueError( 'max_items must be a multiple of 5 between 5 and 1000.' )

			return max_items

		except Exception as e:
			raise

	def validate_offset( offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Require a multiple of five from 0 through 150000.

		Args:
		    offset (int): Pagination offset, a multiple of five from 0 through 150000.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'offset', offset )

			if offset < 0 or offset > 150000 or offset % 5 != 0:
				raise ValueError( 'offset must be a multiple of 5 between 0 and 150000.' )

			return offset

		except Exception as e:
			raise

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a ScienceBase catalog request.

		Purpose:
		    Validate the relative endpoint and optional dictionary, omit None and blank strings,
		    issue a GET request, require a JSON object, and reject provider errors or integer status
		    values of at least 400.

		Args:
		    endpoint (str): Relative path 'items' or 'item/{id}', with one nonempty ID segment and
		        no query, fragment, or parent-directory marker.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )


			state.endpoint = validate_endpoint( endpoint )
			throw_if( 'time', time )
			state.timeout = time
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }


			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'ScienceBase returned an invalid JSON payload.' )
			if state.payload.get( 'error' ) or state.payload.get( 'errors' ) or (isinstance( state.payload.get( 'status' ), int ) and state.payload[ 'status' ] >= 400):
				raise ValueError( 'ScienceBase returned an API error.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
		"""Validate a relative ScienceBase endpoint.

		Purpose:
		    Trim surrounding whitespace and slashes, reject full HTTP(S) URLs and parent-directory
		    markers, and require items or a single nonempty item ID path without query or fragment.

		Args:
		    endpoint (str): Relative path 'items' or 'item/{id}', with one nonempty ID segment and
		        no query, fragment, or parent-directory marker.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Exception: Raised when endpoint validation fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			value = endpoint.strip( ).strip( '/' )

			if not value:
				raise ValueError( 'endpoint cannot be empty.' )

			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'endpoint must be a path segment, not a full URL.' )

			if '..' in value:
				raise ValueError( 'endpoint cannot contain parent-directory markers.' )

			if value != 'items' and (not value.startswith( 'item/' ) or not value[ 5: ] or '/' in value[ 5: ] or '?' in value or '#' in value):
				raise ValueError( "endpoint must be 'items' or 'item/{id}'." )

			return value

		except Exception as e:
			raise

	def coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under items, results, or
		    data in a dictionary payload, or wrap a standalone dictionary. Return an empty list for
		    other payloads.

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

			for key in [ 'items', 'results', 'data' ]:
				value = payload.get( key, None )

				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]

			return [ payload ]

		except Exception as e:
			raise

	def shape_item_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape ScienceBase item records.

		Purpose:
		    Apply single-item shaping to each supplied record.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Shaped ScienceBase item rows.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				rows.append( shape_single_item( item ) )

			return rows

		except Exception as e:
			raise

	def shape_single_item( item: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Shape a ScienceBase item.

		Purpose:
		    Extract item metadata, flag non-None spatial metadata, count file, web-link and contact
		    lists, and retain the raw item. Non-dictionary input is replaced with an empty
		    dictionary.

		Args:
		    item (Dict[str, Any]): Decoded ScienceBase item dictionary.

		Returns:
		    Dict[str, Any]: Item ID, title, type, updated date, summary, spatial flag, counts, and
		        raw item.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			if not isinstance( item, dict ):
				item = { }

			files = item.get( 'files', [ ] ) or [ ]
			file_count = len( files ) if isinstance( files, list ) else 0

			web_links = item.get( 'webLinks', [ ] ) or [ ]
			link_count = len( web_links ) if isinstance( web_links, list ) else 0

			contacts = item.get( 'contacts', [ ] ) or [ ]
			contact_count = len( contacts ) if isinstance( contacts, list ) else 0

			return { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
					'Type': item.get( 'itemType', '' ),
					'Updated': (item.get( 'dateUpdated', None ) or item.get( 'lastUpdated', '' )),
					'Summary': (item.get( 'summary', None ) or item.get( 'body', '' )),
					'Has Spatial Metadata': item.get( 'spatial', None ) is not None,
					'File Count': file_count, 'Web Link Count': link_count,
					'Contact Count': contact_count, 'Raw Item': item }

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
		"""Summarize shaped ScienceBase records.

		Purpose:
		    Count rows and rows with spatial metadata, and retain the first title and type.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_title, first_type, and spatial_count.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_title = ''
			first_type = ''
			spatial_count = 0

			for row in rows or [ ]:
				if row.get( 'Has Spatial Metadata', False ):
					spatial_count += 1

			if rows:
				first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
				first_type = str( rows[ 0 ].get( 'Type', '' ) or '' )

			return { 'count': count, 'first_title': first_title, 'first_type': first_type,
					'spatial_count': spatial_count }

		except Exception as e:
			raise

	try:
		state.mode = 'items'
		state.query_text = q
		state.max_items = validate_max_items( max_items )
		state.offset = validate_offset( offset )
		state.fields = fields
		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='items', params={ 'q': state.query_text, 'max': state.max_items,
				'offset': state.offset, 'fields': state.fields, 'format': 'json' }, time=state.timeout )

		records = coalesce_records( state.payload )
		rows = shape_item_rows( records )
		return package_response( rows )
	except Exception as e:
		raise
