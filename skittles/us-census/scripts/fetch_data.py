"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_data.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_data.py' company='Terry D. Eppler'>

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
    fetch_data.py — CensusData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_data( year: str, dataset: str, fields: str, geography_for: str='', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve Census geographic data.

	Purpose:
	    Validate dataset identifiers, parse predicates and variables, require target geography,
	    and attach optional parent geography and configured API key. Require a JSON table with a
	    list header row and shape its records.

	Args:
	    year (str): Four-digit Census dataset vintage.
	    dataset (str): Dataset path containing slash-separated segments of letters, digits,
	        underscores, or hyphens.
	    fields (str): Nonblank comma-separated Census variable names.
	    geography_for (str): Required Census geography selector for the 'for' parameter.
	    geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
	        to an empty string.
	    predicates (str): Optional newline-separated key=value filters. Defaults to an empty
	        string.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, parameters excluding the key, shaped columns and records, and
	        raw tabular response.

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
	state.api_key = os.getenv( 'CENSUS_API_KEY' )
	state.base_url = 'https://api.census.gov/data'
	state.year = None
	state.dataset = None
	state.mode = None
	state.fields = [ ]
	state.geography_for = None
	state.geography_in = None
	state.predicates = { }
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }

	def parse_predicates( predicates: str='' ) -> Dict[ str, Any ]:
		"""Parse additional Census predicates.

		Purpose:
		    Reset the predicate dictionary, parse nonblank lines on the first equals sign, trim
		    names and values, and reject missing separators or blank keys and values.

		Args:
		    predicates (str): Optional newline-separated key=value filters. Defaults to an empty
		        string.

		Returns:
		    Dict[str, Any]: Parsed predicate names mapped to string values; duplicate names retain
		        the last value.

		Raises:
		    Exception: Raised when a predicate line is malformed.
		"""
		try:
			state.predicates = { }
			text = ( predicates or '' ).strip( )

			if not text:
				return state.predicates

			for line in text.splitlines( ):
				clean = str( line or '' ).strip( )

				if not clean:
					continue

				if '=' not in clean:
					raise ValueError( 'Each Census predicate line must use key=value format.' )

				key, value = clean.split( '=', 1 )
				key = key.strip( )
				value = value.strip( )

				throw_if( 'predicate key', key )
				throw_if( 'predicate value', value )

				state.predicates[ key ] = value

			return state.predicates

		except Exception as e:
			raise

	def normalize_fields( fields: str ) -> str:
		"""Parse Census variable selection.

		Purpose:
		    Split comma-separated names, trim and discard blank entries, retain the resulting list,
		    and reject an empty selection.

		Args:
		    fields (str): Nonblank comma-separated Census variable names.

		Returns:
		    str: Comma-separated nonblank variable names.

		Raises:
		    Exception: Raised when field selection is missing or cannot produce any variables.
		"""
		try:
			throw_if( 'fields', fields )

			state.fields = [ field.strip( ) for field in fields.split( ',' ) if
					field and field.strip( ) ]

			if not state.fields:
				raise ValueError( 'At least one Census field is required.' )

			return ','.join( state.fields )

		except Exception as e:
			raise

	def shape_table( rows: List[ Any ] ) -> Dict[ str, Any ]:
		"""Convert Census table rows to records.

		Purpose:
		    Use the first list row as column names, convert subsequent list rows to dictionaries,
		    fill missing cells with empty strings, and ignore extra cells and non-list data rows.

		Args:
		    rows (List[Any]): Census tabular response containing a header row followed by records.

		Returns:
		    Dict[str, Any]: Column names, row dictionaries, and record count; empty collections for
		        empty input.

		Raises:
		    Exception: Raised when table shaping fails.
		"""
		try:
			if not rows:
				return { 'columns': [ ], 'rows': [ ], 'count': 0, }

			headers = rows[ 0 ] if isinstance( rows[ 0 ], list ) else [ ]
			data_rows = rows[ 1: ] if len( rows ) > 1 else [ ]
			records: List[ Dict[ str, Any ] ] = [ ]

			for row in data_rows:
				if isinstance( row, list ) and headers:
					records.append( { headers[ index ]: row[ index ] if index < len( row ) else ''
							for index in range( len( headers ) ) } )

			return { 'columns': headers, 'rows': records, 'count': len( records ), }

		except Exception as e:
			raise

	try:
		throw_if( 'year', year )
		throw_if( 'dataset', dataset )
		throw_if( 'fields', fields )
		throw_if( 'geography_for', geography_for )


		state.mode = 'data'
		state.year = year
		state.dataset = dataset
		state.geography_for = geography_for
		state.geography_in = geography_in
		state.predicates = parse_predicates( predicates )
		throw_if( 'time', time )
		state.timeout = time
		if not re.fullmatch( r'\d{4}', state.year ):
			raise ValueError( 'year must be a four-digit Census vintage.' )
		if not re.fullmatch( r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*', state.dataset ):
			raise ValueError( 'dataset must contain valid Census dataset path segments.' )
		state.url = f'{state.base_url}/{state.year}/{state.dataset}'
		state.params = { 'get': normalize_fields( fields ), 'for': state.geography_for, }

		if state.geography_in:
			state.params[ 'in' ] = state.geography_in

		if state.predicates:
			state.params.update( state.predicates )

		if state.api_key:
			state.params[ 'key' ] = state.api_key

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )
		state.payload = state.response.json( )
		if not isinstance( state.payload, list ) or not state.payload or not isinstance( state.payload[ 0 ], list ):
			raise ValueError( 'Census data response must be a table with a header row.' )
		state.result = { 'mode': state.mode, 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'key' },
				'data': shape_table( state.payload ), 'raw': state.payload, }

		return state.result

	except Exception as e:
		raise
