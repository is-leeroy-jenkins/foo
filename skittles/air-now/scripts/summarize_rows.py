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
    summarize_rows.py — AirNow skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
	"""Summarize air-quality rows.

	Purpose:
	    Count rows, retain the first nonempty reporting area, and find the maximum convertible
	    AQI with its associated pollutant and category.

	Args:
	    rows (List[Dict[str, Any]]): Shaped row dictionaries.

	Returns:
	    Dict[str, Any]: Count, max_aqi, dominant_parameter, top_category, and reporting_area.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	try:
		count = len( rows or [ ] )
		max_aqi = None
		dominant_parameter = ''
		top_category = ''
		reporting_area = ''

		for row in rows or [ ]:
			if not reporting_area and row.get( 'Reporting Area', '' ):
				reporting_area = str( row.get( 'Reporting Area', '' ) )

			aqi_value = row.get( 'AQI', None )

			try:
				if aqi_value is not None:
					if max_aqi is None or float( aqi_value ) > float( max_aqi ):
						max_aqi = float( aqi_value )
						dominant_parameter = str( row.get( 'Parameter Name', '' ) or '' )
						top_category = str( row.get( 'Category', '' ) or '' )

			except Exception:
				pass

		return { 'count': count, 'max_aqi': max_aqi, 'dominant_parameter': dominant_parameter,
				'top_category': top_category, 'reporting_area': reporting_area }

	except Exception as e:
		raise
