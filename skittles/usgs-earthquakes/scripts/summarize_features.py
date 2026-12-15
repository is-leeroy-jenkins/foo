"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                summarize_features.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='summarize_features.py' company='Terry D. Eppler'>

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
    summarize_features.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple

def summarize_features( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
	"""Summarize shaped earthquake rows.

	Purpose:
	    Count rows, find the greatest convertible magnitude and associated place, and retain the
	    first nonempty event time encountered.

	Args:
	    rows (List[Dict[str, Any]]): Shaped row dictionaries.

	Returns:
	    Dict[str, Any]: Count, maximum magnitude, strongest place, and most_recent (first
	        nonempty event time, not necessarily chronological maximum).

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		count = len( rows or [ ] )
		max_magnitude = None
		strongest_place = ''
		most_recent = ''

		for row in rows or [ ]:
			magnitude = row.get( 'Magnitude', None )

			if magnitude is not None:
				try:
					if max_magnitude is None or float( magnitude ) > float( max_magnitude ):
						max_magnitude = float( magnitude )
						strongest_place = str( row.get( 'Place', '' ) )
				except Exception:
					pass

			if not most_recent and row.get( 'Time', '' ):
				most_recent = str( row.get( 'Time', '' ) )

		return { 'count': count, 'max_magnitude': max_magnitude,
				'strongest_place': strongest_place, 'most_recent': most_recent }

	except Exception as e:
		raise
