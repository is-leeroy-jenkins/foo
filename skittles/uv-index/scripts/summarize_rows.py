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
    summarize_rows.py — UvIndex skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math
from typing import Any, Dict, Optional, Pattern, List, Tuple

def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
	"""Summarize UV forecast rows.

	Purpose:
	    Count rows, retain the first nonempty location and alert, and find the maximum finite
	    convertible UV value using supported alternate field names.

	Args:
	    rows (List[Dict[str, Any]]): Shaped row dictionaries.

	Returns:
	    Dict[str, Any]: Count, max_uv, first_location, and first_alert.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		count = len( rows or [ ] )
		max_uv = None
		first_location = ''
		first_alert = ''

		for row in rows or [ ]:
			if not first_location:
				first_location = str( row.get( 'City', '' ) or row.get( 'Zip', '' ) or
				                      row.get( 'State', '' ) or '' )

			if not first_alert:
				first_alert = str( row.get( 'Uv Alert', '' ) or row.get( 'Alert', '' ) or '' )

			uv_value = row.get( 'Uv Value' )
			if uv_value is None:
				uv_value = row.get( 'Index' )
			if uv_value is None:
				uv_value = row.get( 'Uv Index' )

			try:
				if uv_value is not None and str( uv_value ).strip( ):
					value = float( uv_value )
					if math.isfinite( value ) and (max_uv is None or value > max_uv):
						max_uv = value
			except Exception:
				pass

		return { 'count': count, 'max_uv': max_uv, 'first_location': first_location,
				'first_alert': first_alert }

	except Exception as e:
		raise
