"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_date_range.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_date_range.py' company='Terry D. Eppler'>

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
    validate_date_range.py — ClimateData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import datetime as dt
import time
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
