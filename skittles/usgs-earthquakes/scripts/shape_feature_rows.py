"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_feature_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_feature_rows.py' company='Terry D. Eppler'>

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
    shape_feature_rows.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import datetime as dt
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_feature_rows( features: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape earthquake GeoJSON features.

	Purpose:
	    Extract event properties, longitude, latitude, depth, and UTC timestamps into
	    display-oriented dictionaries.

	Args:
	    features (List[Dict[str, Any]]): GeoJSON feature dictionaries.

	Returns:
	    List[Dict[str, Any]]: Event rows containing identifiers, magnitude, location, times,
	        alert, status, tsunami flag, felt reports, depth, coordinates, event type, and URL.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""

	def epoch_millis_to_iso( value: Any ) -> str:
		"""Convert an epoch timestamp to UTC ISO text.

		Purpose:
		    Convert milliseconds since the Unix epoch to seconds and produce a timezone-aware UTC
		    ISO string; return an empty string on missing or invalid input.

		Args:
		    value (Any): Epoch milliseconds convertible to float, or None.

		Returns:
		    str: UTC ISO 8601 datetime or an empty string.
		"""
		try:
			if value is None:
				return ''

			return dt.datetime.fromtimestamp( float( value ) / 1000.0, tz=dt.timezone.utc
			).isoformat( )

		except Exception:
			return ''

	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for feature in features or [ ]:
			properties = feature.get( 'properties', { } ) or { }
			geometry = feature.get( 'geometry', { } ) or { }
			coordinates = geometry.get( 'coordinates', [ ] ) or [ ]

			longitude = coordinates[ 0 ] if len( coordinates ) > 0 else None
			latitude = coordinates[ 1 ] if len( coordinates ) > 1 else None
			depth = coordinates[ 2 ] if len( coordinates ) > 2 else None
			event_time = epoch_millis_to_iso( properties.get( 'time' ) )
			updated_time = epoch_millis_to_iso( properties.get( 'updated' ) )

			rows.append( { 'Id': feature.get( 'id', '' ),
					'Magnitude': properties.get( 'mag', None ),
					'Place': properties.get( 'place', '' ), 'Time': event_time,
					'Updated': updated_time, 'Alert': properties.get( 'alert', '' ),
					'Status': properties.get( 'status', '' ),
					'Tsunami': properties.get( 'tsunami', None ),
					'Felt Reports': properties.get( 'felt', None ), 'Depth (km)': depth,
					'Latitude': latitude, 'Longitude': longitude,
					'Event Type': properties.get( 'type', '' ),
					'URL': properties.get( 'url', '' ) } )

		return rows

	except Exception as e:
		raise
