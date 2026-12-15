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
    validate_date_range.py — TidesAndCurrents skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import datetime as dt
import re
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

def validate_date_range( begin_date: str, end_date: str ) -> Tuple[ str, str ]:
	"""Validate a NOAA calendar date interval.

	Purpose:
	    Require eight digits for each date, parse valid calendar dates, and reject reversed
	    intervals.

	Args:
	    begin_date (str): Valid calendar date in YYYYMMDD format.
	    end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.

	Returns:
	    Tuple[str, str]: Trimmed begin and end date strings.

	Raises:
	    Exception: Raised when the supplied value fails validation.
	"""
	try:
		throw_if( 'begin_date', begin_date )
		throw_if( 'end_date', end_date )

		begin_value = begin_date.strip( )
		end_value = end_date.strip( )

		if not re.fullmatch( r'\d{8}', begin_value ):
			raise ValueError( 'begin_date must use YYYYMMDD format.' )

		if not re.fullmatch( r'\d{8}', end_value ):
			raise ValueError( 'end_date must use YYYYMMDD format.' )

		try:
			begin_time = dt.datetime.strptime( begin_value, '%Y%m%d' )
			end_time = dt.datetime.strptime( end_value, '%Y%m%d' )
		except ValueError as exc:
			raise ValueError( 'begin_date and end_date must be valid calendar dates.' ) from exc
		if begin_time > end_time:
			raise ValueError( 'begin_date must be on or before end_date.' )

		return begin_value, end_value

	except Exception as e:
		raise
