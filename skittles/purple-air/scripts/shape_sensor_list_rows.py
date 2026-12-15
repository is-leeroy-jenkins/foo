"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_sensor_list_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_sensor_list_rows.py' company='Terry D. Eppler'>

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
    shape_sensor_list_rows.py — PurpleAir skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_sensor_list_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape PurpleAir sensor list records.

	Purpose:
	    Map each array record to provider field names by position, fill missing cells with None,
	    and extract fixed display columns.

	Args:
	    payload (Dict[str, Any]): Decoded provider response object.

	Returns:
	    List[Dict[str, Any]]: Sensor index, name, PM2.5, temperature, humidity, coordinates,
	        last seen, and location type rows.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		if not isinstance( payload, dict ):
			return rows

		fields = payload.get( 'fields', [ ] ) or [ ]
		data = payload.get( 'data', [ ] ) or [ ]

		for record in data:
			if not isinstance( record, list ):
				continue

			sensor = { fields[ index ]: record[ index ] if index < len( record ) else None for
					index in range( len( fields ) ) }

			rows.append( { 'Sensor Index': sensor.get( 'sensor_index', None ),
					'Name': sensor.get( 'name', '' ), 'PM2.5': sensor.get( 'pm2.5', None ),
					'Temperature': sensor.get( 'temperature', None ),
					'Humidity': sensor.get( 'humidity', None ),
					'Latitude': sensor.get( 'latitude', None ),
					'Longitude': sensor.get( 'longitude', None ),
					'Last Seen': sensor.get( 'last_seen', None ),
					'Location Type': sensor.get( 'location_type', None ) } )

		return rows

	except Exception as e:
		raise
