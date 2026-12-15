"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_table.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_table.py' company='Terry D. Eppler'>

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
    shape_table.py — CensusData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_table( rows: List[ Any ] ) -> Dict[ str, Any ]:
	"""Convert Census table rows to records.

	Purpose:
	    Use the first list row as column names, convert subsequent list rows to dictionaries,
	    fill missing cells with empty strings, and ignore extra cells and non-list data rows.

	Args:
	    rows (List[Any]): Census tabular response containing a header row followed by records.

	Returns:
	    Dict[str, Any]: Column names, row dictionaries, and record count; empty collections for
	        empty input.

	Raises:
	    Exception: Raised when table shaping fails.
	"""
	try:
		if not rows:
			return { 'columns': [ ], 'rows': [ ], 'count': 0, }

		headers = rows[ 0 ] if isinstance( rows[ 0 ], list ) else [ ]
		data_rows = rows[ 1: ] if len( rows ) > 1 else [ ]
		records: List[ Dict[ str, Any ] ] = [ ]

		for row in data_rows:
			if isinstance( row, list ) and headers:
				records.append( { headers[ index ]: row[ index ] if index < len( row ) else ''
						for index in range( len( headers ) ) } )

		return { 'columns': headers, 'rows': records, 'count': len( records ), }

	except Exception as e:
		raise
