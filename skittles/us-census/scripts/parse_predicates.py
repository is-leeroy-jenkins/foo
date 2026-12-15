"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                parse_predicates.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='parse_predicates.py' company='Terry D. Eppler'>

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
    parse_predicates.py — CensusData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
from typing import Any, Dict, Optional, Pattern, List, Tuple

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
