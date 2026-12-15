"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_date_pair.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_date_pair.py' company='Terry D. Eppler'>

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
    validate_date_pair.py — EoNet skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import datetime as dt
from typing import Any, Dict, Optional, Pattern, List, Tuple

def validate_date_pair( start_date: str='', end_date: str='' ) -> Tuple[ str, str ]:
	"""Validate optional EONET date bounds.

	Purpose:
	    Trim both dates, require both or neither, parse nonempty dates using YYYY-MM-DD, and
	    reject reversed intervals.

	Args:
	    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
	        Defaults to an empty string.
	    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
	        Defaults to an empty string.

	Returns:
	    Tuple[str, str]: Trimmed start and end values, both empty when omitted.

	Raises:
	    Exception: Raised when dates are incomplete, invalid, or reversed.
	"""
	try:
		start_value = ( start_date or '' ).strip( )
		end_value = ( end_date or '' ).strip( )

		if ( start_value != '' ) != ( end_value != '' ):
			raise ValueError( 'start_date and end_date must either both be supplied or both be '
			                  'blank.' )

		if start_value and end_value:
			try:
				start_time = dt.datetime.strptime( start_value, '%Y-%m-%d' )
				end_time = dt.datetime.strptime( end_value, '%Y-%m-%d' )
			except ValueError as exc:
				raise ValueError( 'EONET dates must use valid YYYY-MM-DD values.' ) from exc
			if start_time > end_time:
				raise ValueError( 'start_date must be on or before end_date.' )

		return start_value, end_value

	except Exception as e:
		raise
