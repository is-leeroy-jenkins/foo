"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_item_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_item_rows.py' company='Terry D. Eppler'>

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
    shape_item_rows.py — USGSScienceBase skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_item_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape ScienceBase item records.

	Purpose:
	    Apply single-item shaping to each supplied record.

	Args:
	    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

	Returns:
	    List[Dict[str, Any]]: Shaped ScienceBase item rows.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""

	def shape_single_item( item: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Shape a ScienceBase item.

		Purpose:
		    Extract item metadata, flag non-None spatial metadata, count file, web-link and contact
		    lists, and retain the raw item. Non-dictionary input is replaced with an empty
		    dictionary.

		Args:
		    item (Dict[str, Any]): Decoded ScienceBase item dictionary.

		Returns:
		    Dict[str, Any]: Item ID, title, type, updated date, summary, spatial flag, counts, and
		        raw item.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			if not isinstance( item, dict ):
				item = { }

			files = item.get( 'files', [ ] ) or [ ]
			file_count = len( files ) if isinstance( files, list ) else 0

			web_links = item.get( 'webLinks', [ ] ) or [ ]
			link_count = len( web_links ) if isinstance( web_links, list ) else 0

			contacts = item.get( 'contacts', [ ] ) or [ ]
			contact_count = len( contacts ) if isinstance( contacts, list ) else 0

			return { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
					'Type': item.get( 'itemType', '' ),
					'Updated': (item.get( 'dateUpdated', None ) or item.get( 'lastUpdated', '' )),
					'Summary': (item.get( 'summary', None ) or item.get( 'body', '' )),
					'Has Spatial Metadata': item.get( 'spatial', None ) is not None,
					'File Count': file_count, 'Web Link Count': link_count,
					'Contact Count': contact_count, 'Raw Item': item }

		except Exception as e:
			raise

	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			rows.append( shape_single_item( item ) )

		return rows

	except Exception as e:
		raise
