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
    fetch_datasets.py — ClimateData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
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

def fetch_datasets( keyword: str='', start_date: str='', end_date: str='', limit: int=25, offset: int=0, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search NCEI climate datasets.

	Purpose:
	    Validate integer paging and optional ISO date filters, query the datasets search path
	    with keyword and date parameters, and package shaped metadata.

	Args:
	    keyword (str): Optional dataset-search keyword. Defaults to an empty string.
	    start_date (str): ISO 8601 start date or datetime. Defaults to an empty string.
	    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
	        supplied; both must consistently include or omit timezone information. Defaults to
	        an empty string.
	    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	        25.
	    offset (int): Integer offset from 0 through 10000; booleans are rejected. Defaults to 0.
	    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	        Defaults to 20.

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
	state.data_url = 'https://www.ncei.noaa.gov/access/services/data/v1'
	state.search_url = 'https://www.ncei.noaa.gov/access/services/search/v1'
	state.mode = 'datasets'
	state.keyword = ''
	state.dataset = ''
	state.start_date = ''
	state.end_date = ''
	state.stations = ''
	state.data_types = ''
	state.limit = 25
	state.offset = 0
	state.params = { }
	state.payload = [ ]
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def validate_limit( limit: int ) -> int:
		"""Validate the record limit.

		Purpose:
		    Require an integer from 1 through 500, excluding booleans.

		Args:
		    limit (int): Integer record limit from 1 through 500; booleans are rejected.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'limit', limit )

			if type( limit ) is not int or limit < 1 or limit > 500:
				raise ValueError( 'limit must be between 1 and 500.' )

			return limit

		except Exception as e:
			raise

	def validate_offset( offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Require an integer from 0 through 10000, excluding booleans.

		Args:
		    offset (int): Integer offset from 0 through 10000; booleans are rejected.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'offset', offset )

			if type( offset ) is not int or offset < 0 or offset > 10000:
				raise ValueError( 'offset must be between 0 and 10000.' )

			return offset

		except Exception as e:
			raise

	def validate_date_range( start_date: str, end_date: str ) -> Tuple[ str, str ]:
		"""Validate a climate observation date range.

		Purpose:
		    Trim both values, parse ISO 8601 dates or datetimes with Z/z interpreted as UTC, reject
		    mixed timezone-aware and naive values, and require a nondecreasing interval.

		Args:
		    start_date (str): ISO 8601 start date or datetime.
		    end_date (str): ISO 8601 end date or datetime, no earlier than the start when both are
		        supplied; both must consistently include or omit timezone information.

		Returns:
		    Tuple[str, str]: Trimmed original start and end date strings.

		Raises:
		    Exception: Raised when dates are missing, invalid, incompatible, or reversed.
		"""
		try:
			throw_if( 'start_date', start_date )
			throw_if( 'end_date', end_date )
			start_value = start_date.strip( )
			end_value = end_date.strip( )
			try:
				start_time = dt.datetime.fromisoformat( start_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
				end_time = dt.datetime.fromisoformat( end_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
			except ValueError as exc:
				raise ValueError( 'Dates must be valid ISO 8601 values.' ) from exc
			if (start_time.tzinfo is None) != (end_time.tzinfo is None):
				raise ValueError( 'Both dates must use compatible time zones.' )
			if start_time > end_time:
				raise ValueError( 'start_date must be on or before end_date.' )

			return start_value, end_value
		except Exception as e:
			raise

	def request( url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an NCEI Access Services request.

		Purpose:
		    Validate URL, parameter dictionary and positive integer timeout, omit None and blank
		    strings, issue a GET request, require a JSON list or object, and reject provider error
		    fields.

		Args:
		    url (str): Nonblank request URL.
		    params (Dict[str, Any]): Request parameter dictionary.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )
			throw_if( 'params', params )

			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			state.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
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
			content_type = str( state.response.headers.get( 'Content-Type', '' ) ).lower( )
			if 'application/json' in content_type or '+json' in content_type:
				state.payload = state.response.json( )
			else:
				state.payload = state.response.text or ''
			if not isinstance( state.payload, (dict, list) ):
				raise ValueError( 'NOAA returned a non-JSON response.' )
			if isinstance( state.payload, dict ) and any( state.payload.get( key ) for key in ('error', 'errors', 'errorMessage', 'errorCode') ):
				raise ValueError( 'NOAA reported a provider error.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under results, data, items,
		    or records in a dictionary payload, or wrap a standalone dictionary. Return an empty
		    list for other payloads.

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

			for key in [ 'results', 'data', 'items', 'records' ]:
				value = payload.get( key, None )

				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]

			return [ payload ]

		except Exception as e:
			raise

	def shape_dataset_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape climate dataset metadata.

		Purpose:
		    Extract identifier, dataset, title, description, and date bounds using alternate
		    provider field names.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented climate dataset rows.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				rows.append( { 'Id': item.get( 'id', '' ),
						'Dataset': (item.get( 'dataset', None ) or item.get( 'name', '' )),
						'Title': (item.get( 'title', None ) or item.get( 'name', '' )),
						'Description': (
								item.get( 'description', None ) or item.get( 'summary', '' )),
						'Start Date': item.get( 'startDate', '' ),
						'End Date': item.get( 'endDate', '' ) } )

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
		"""Summarize shaped climate records.

		Purpose:
		    Count rows and derive the first title and dataset from the first row's available
		    metadata fields.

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
					rows[ 0 ].get( 'Title', '' ) or rows[ 0 ].get( 'Station', '' ) or rows[
						0 ].get( 'Date', '' ) or rows[ 0 ].get( 'Start Date', '' ) or '' )
				first_dataset = str(
					rows[ 0 ].get( 'Dataset', '' ) or rows[ 0 ].get( 'Datatype', '' ) or rows[
						0 ].get( 'Data Type', '' ) or '' )

			return { 'count': count, 'first_title': first_title, 'first_dataset': first_dataset }

		except Exception as e:
			raise

	try:
		throw_if( 'limit', limit )
		throw_if( 'offset', offset )


		state.mode = 'datasets'
		state.keyword = ( keyword or '' ).strip( )
		state.start_date = ( start_date or '' ).strip( )
		state.end_date = ( end_date or '' ).strip( )
		state.limit = validate_limit( limit )
		state.offset = validate_offset( offset )
		throw_if( 'time', time )
		state.timeout = time
		if state.start_date and state.end_date:
			state.start_date, state.end_date = validate_date_range( state.start_date,
				state.end_date )
		else:
			for date_value in (state.start_date, state.end_date):
				if date_value:
					try:
						dt.datetime.fromisoformat( date_value.replace( 'Z', '+00:00' ).replace( 'z', '+00:00' ) )
					except ValueError as exc:
						raise ValueError( 'Dates must be valid ISO 8601 values.' ) from exc

		request( url=f'{state.search_url}/datasets', params={ 'keyword': state.keyword,
				'startDate': state.start_date, 'endDate': state.end_date, 'limit': state.limit,
				'offset': state.offset }, time=state.timeout )
		records = coalesce_records( state.payload )
		rows = shape_dataset_rows( records )
		return package_response( rows )

	except Exception as e:
		raise
