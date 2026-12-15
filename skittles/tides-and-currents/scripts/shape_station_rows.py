"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_station_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_station_rows.py' company='Terry D. Eppler'>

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
    shape_station_rows.py — TidesAndCurrents skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_station_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape NOAA station metadata.

	Purpose:
	    Use the first stations list entry, a stations dictionary, or the top-level payload;
	    construct one display-oriented station row even when metadata is empty.

	Args:
	    payload (Dict[str, Any]): Decoded provider response object.

	Returns:
	    List[Dict[str, Any]]: One row containing station ID, name, state, coordinates, timezone,
	        Great Lakes flag, SHEF code, and details link.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		station = payload.get( 'stations', None ) if isinstance( payload, dict ) else None

		if isinstance( station, list ):
			station = station[ 0 ] if station else { }

		if not isinstance( station, dict ):
			station = payload if isinstance( payload, dict ) else { }

		row: Dict[ str, Any ] = { 'Station Id': station.get( 'id', '' ),
				'Name': station.get( 'name', '' ), 'State': station.get( 'state', '' ),
				'Latitude': station.get( 'lat', '' ), 'Longitude': station.get( 'lng', '' ),
				'Time Zone': station.get( 'timezone', '' ),
				'Great Lakes': station.get( 'greatlakes', '' ),
				'Shef Id': station.get( 'shefcode', '' ),
				'Details Link': station.get( 'self', '' ) }

		return [ row ]

	except Exception as e:
		raise
