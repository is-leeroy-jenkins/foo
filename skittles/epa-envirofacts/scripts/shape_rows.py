"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_rows.py' company='Terry D. Eppler'>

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
    shape_rows.py — EnviroFacts skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape provider records for display.

	Purpose:
	    Skip non-dictionary records and replace underscores in field names with spaces before
	    applying title case; preserve associated values unless transformed keys collide.

	Args:
	    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

	Returns:
	    List[Dict[str, Any]]: Display-oriented row dictionaries.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			if not isinstance( item, dict ):
				continue

			row: Dict[ str, Any ] = { }

			for key, value in item.items( ):
				friendly_key = str( key ).replace( '_', ' ' ).title( )
				row[ friendly_key ] = value

			rows.append( row )

		return rows

	except Exception as e:
		raise
