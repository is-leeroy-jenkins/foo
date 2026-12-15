"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_event_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_event_rows.py' company='Terry D. Eppler'>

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
    shape_event_rows.py — EoNet skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_event_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape EONET natural-event records.

	Purpose:
	    Extract event metadata and derive status from the closed date. Use the last geometry
	    list entry and extract coordinates only for point geometry.

	Args:
	    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

	Returns:
	    List[Dict[str, Any]]: Event IDs, titles, status, closed dates, categories, sources,
	        geometry counts and metadata, point coordinates, links, and descriptions.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			categories = item.get( 'categories', [ ] ) or [ ]
			sources = item.get( 'sources', [ ] ) or [ ]
			geometry = item.get( 'geometry', [ ] ) or [ ]
			last_geometry = geometry[ -1 ] if isinstance( geometry, list ) and geometry else { }
			if not isinstance( last_geometry, dict ):
				last_geometry = { }
			coordinates = last_geometry.get( 'coordinates', [ ] ) or [ ]
			geometry_type = str( last_geometry.get( 'type', '' ) or '' )
			latitude = None
			longitude = None

			if geometry_type.lower( ) == 'point' and isinstance( coordinates, list ):
				longitude = coordinates[ 0 ] if len( coordinates ) > 0 else None
				latitude = coordinates[ 1 ] if len( coordinates ) > 1 else None

			category_titles = ', '.join( [
					str( category.get( 'title', category.get( 'id', '' ) ) ) for category in
					categories if isinstance( category, dict ) ] )
			source_ids = ', '.join( [ str( source.get( 'id', source.get( 'title', '' ) ) ) for
					source in sources if isinstance( source, dict ) ] )
			closed_date = str( item.get( 'closed', '' ) or '' )
			status = 'closed' if closed_date else 'open'

			rows.append( { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
					'Status': status, 'Closed Date': closed_date, 'Categories':
						category_titles,
					'Sources': source_ids, 'Geometry Count': len( geometry ) if isinstance( geometry, list ) else 0,
					'Last Geometry Type': geometry_type,
					'Last Geometry Date': last_geometry.get( 'date', '' ), 'Latitude':
						latitude,
					'Longitude': longitude, 'Link': item.get( 'link', '' ),
					'Description': item.get( 'description', '' ) } )

		return rows

	except Exception as e:
		raise
