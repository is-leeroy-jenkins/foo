"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_product_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_product_rows.py' company='Terry D. Eppler'>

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
    shape_product_rows.py — USGSTheNationalMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_product_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape product metadata records.

	Purpose:
	    Extract title, dataset, format, publication date, size, download and metadata URLs, and
	    bounding box using alternate provider field names.

	Args:
	    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

	Returns:
	    List[Dict[str, Any]]: Display-oriented product rows.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			download_url = (
					item.get( 'downloadURL', None ) or item.get( 'downloadUrl', None ) or
					item.get( 'url', '' ))
			meta_url = (
					item.get( 'metaUrl', None ) or item.get( 'metadataUrl', None ) or
					item.get( 'metaURL', '' ))
			bbox = (
					item.get( 'bbox', None ) or item.get( 'boundingBox', None ) or item.get(
				'extent', '' ))

			rows.append( { 'Title': (
					item.get( 'title', None ) or item.get( 'name', None ) or item.get(
				'displayName', '' )),
					'Dataset': (
							item.get( 'dataset', None ) or item.get( 'datasets', None ) or
							item.get( 'sourceDataSet', '' )),
					'Product Format': (
							item.get( 'format', None ) or item.get( 'prodFormat', None ) or
							item.get( 'productFormat', '' )),
					'Publication Date': (
							item.get( 'publicationDate', None ) or item.get( 'dateCreated',
						None ) or item.get( 'lastUpdated', '' )),
					'Size': (
							item.get( 'size', None ) or item.get( 'filesize', None ) or
							item.get( 'fileSize', '' )),
					'Download URL': download_url, 'Metadata URL': meta_url,
					'Bounding Box': bbox } )

		return rows

	except Exception as e:
		raise
