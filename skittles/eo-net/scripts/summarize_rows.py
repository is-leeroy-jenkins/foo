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
    summarize_rows.py — EoNet skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
	"""Summarize shaped EONET records.

	Purpose:
	    Count rows, count rows with open status, and retain the first title and categories.

	Args:
	    rows (List[Dict[str, Any]]): Shaped row dictionaries.

	Returns:
	    Dict[str, Any]: Count, open_count, first_title, and first_categories.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	try:
		count = len( rows or [ ] )
		open_count = 0
		first_title = ''
		first_categories = ''

		for row in rows or [ ]:
			if str( row.get( 'Status', '' ) ).lower( ) == 'open':
				open_count += 1

		if rows:
			first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
			first_categories = str( rows[ 0 ].get( 'Categories', '' ) or '' )

		return { 'count': count, 'open_count': open_count, 'first_title': first_title,
				'first_categories': first_categories }

	except Exception as e:
		raise
