"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                table_to_records.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='table_to_records.py' company='Terry D. Eppler'>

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
    table_to_records.py — AstroQuery skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple
from astropy.table import Table

def table_to_records( table: Table | None ) -> List[ Dict[ str, Any ] ]:
	"""Convert an Astropy table to text records.

	Purpose:
	    Convert each cell to a string, substituting an empty string for individual conversion
	    failures; return no records for None.

	Args:
	    table (Table | None): Astropy table or None.

	Returns:
	    List[Dict[str, Any]]: Row dictionaries containing string values.

	Raises:
	    Exception: Raised when table-level conversion fails.
	"""
	try:
		if table is None:
			return [ ]

		records: List[ Dict[ str, Any ] ] = [ ]
		for row in table:
			record: Dict[ str, Any ] = { }
			for col in table.colnames:
				try:
					value = row[ col ]
					record[ str( col ) ] = str( value )
				except Exception:
					record[ str( col ) ] = ''
			records.append( record )

		return records

	except Exception as exc:
		raise
