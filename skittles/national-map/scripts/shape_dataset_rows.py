"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_dataset_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_dataset_rows.py' company='Terry D. Eppler'>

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
    shape_dataset_rows.py — USGSTheNationalMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_dataset_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape dataset metadata records.

	Purpose:
	    Extract dataset identifier, tag, name, category, type, and description using alternate
	    provider field names.

	Args:
	    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

	Returns:
	    List[Dict[str, Any]]: Display-oriented dataset metadata rows.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			rows.append( { 'Id': item.get( 'id', '' ), 'Dataset': (
					item.get( 'sbDatasetTag', None ) or item.get( 'dataset', None ) or
					item.get( 'tag', '' )),
					'Name': (item.get( 'sbDatasetName', None ) or item.get( 'name', '' )),
					'Category': item.get( 'category', '' ), 'Type': item.get( 'type', '' ),
					'Description': (
							item.get( 'description', None ) or item.get( 'summary', '' )) } )

		return rows

	except Exception as e:
		raise
