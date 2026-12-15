"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                normalize_fields.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='normalize_fields.py' company='Terry D. Eppler'>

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
    normalize_fields.py — PurpleAir skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os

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

def normalize_fields( fields: str, default_fields: str ) -> str:
	"""Normalize a sensor field selection.

	Purpose:
	    Use default fields when the requested string is blank, trim comma-separated names,
	    discard blank entries, require at least one field, and retain the joined selection.

	Args:
	    fields (str): Requested comma-separated fields, or blank to use defaults.
	    default_fields (str): Nonblank fallback comma-separated fields.

	Returns:
	    str: Normalized comma-separated field selection.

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
	state.base_url = 'https://api.purpleair.com/v1'
	state.api_key = os.getenv( 'PURPLEAIR_API_KEY' )
	state.mode = 'sensors'
	state.endpoint = ''
	state.sensor_index = None
	state.nwlng = None
	state.nwlat = None
	state.selng = None
	state.selat = None
	state.location_type = 0
	state.max_age = 0
	state.modified_since = 0
	state.fields = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	if state.api_key:
		state.headers[ 'X-API-Key' ] = state.api_key
	try:
		throw_if( 'default_fields', default_fields )

		selected = ( fields or '' ).strip( )

		if not selected:
			selected = default_fields.strip( )

		field_list = [ field.strip( ) for field in selected.split( ',' ) if
				field and field.strip( ) ]

		if not field_list:
			raise ValueError( 'At least one PurpleAir field is required.' )

		state.fields = ','.join( field_list )

		return state.fields

	except Exception as e:
		raise
