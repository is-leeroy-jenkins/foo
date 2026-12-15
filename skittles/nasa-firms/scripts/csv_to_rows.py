"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                csv_to_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='csv_to_rows.py' company='Terry D. Eppler'>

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
    csv_to_rows.py — Firms skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import csv
import io
from typing import Any, Dict, Optional, Pattern, List, Tuple

def csv_to_rows( csv_text: str ) -> List[ Dict[ str, Any ] ]:
	"""Parse FIRMS CSV records.

	Purpose:
	    Return no rows for blank text; require at least two nonblank header fields and reject
	    records containing extra cells. Convert field names to title case with spaces, retaining
	    CSV string values and None for missing cells.

	Args:
	    csv_text (str): Raw CSV response text.

	Returns:
	    List[Dict[str, Any]]: Display-oriented CSV record dictionaries.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		text = csv_text or ''

		if not text.strip( ):
			return [ ]

		reader = csv.DictReader( io.StringIO( text ) )
		if not reader.fieldnames or len( reader.fieldnames ) < 2 or any( not name or not name.strip( ) for name in reader.fieldnames ):
			raise ValueError( 'FIRMS response is not valid CSV data.' )
		rows: List[ Dict[ str, Any ] ] = [ ]

		for record in reader:
			if not isinstance( record, dict ) or None in record:
				raise ValueError( 'FIRMS response contains malformed rows.' )

			row: Dict[ str, Any ] = { }

			for key, value in record.items( ):
				friendly_key = str( key ).replace( '_', ' ' ).title( )
				row[ friendly_key ] = value

			rows.append( row )

		return rows

	except Exception as e:
		raise
