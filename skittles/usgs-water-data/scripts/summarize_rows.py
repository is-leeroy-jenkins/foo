"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                summarize_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='summarize_rows.py' company='Terry D. Eppler'>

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
    summarize_rows.py — USGSWaterData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple

def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
	"""Summarize shaped water data rows.

	Purpose:
	    Count records and retain the first row's location, parameter, value, and time as
	    strings, using empty strings when missing or falsey.

	Args:
	    rows (List[Dict[str, Any]]): Shaped row dictionaries.

	Returns:
	    Dict[str, Any]: Count, first_location, first_parameter, first_value, and first_time.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		count = len( rows or [ ] )
		first_location = ''
		first_parameter = ''
		first_value = ''
		first_time = ''

		if rows:
			first_location = str( rows[ 0 ].get( 'Name', '' ) or rows[
				0 ].get( 'Monitoring Location ID', '' ) or '' )
			first_parameter = str( rows[ 0 ].get( 'Parameter Name', '' ) or '' )
			first_value = str( rows[ 0 ].get( 'Value', '' ) or '' )
			first_time = str(
				rows[ 0 ].get( 'Time', '' ) or rows[ 0 ].get( 'Begin Time', '' ) or '' )

		return { 'count': count, 'first_location': first_location,
				'first_parameter': first_parameter, 'first_value': first_value,
				'first_time': first_time }

	except Exception as e:
		raise
