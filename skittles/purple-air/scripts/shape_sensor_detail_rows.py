"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_sensor_detail_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_sensor_detail_rows.py' company='Terry D. Eppler'>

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
    shape_sensor_detail_rows.py — PurpleAir skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_sensor_detail_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape an individual sensor record.

	Purpose:
	    Extract the sensor object and fixed detail fields, using the retained sensor index when
	    the response omits it.

	Args:
	    payload (Dict[str, Any]): Decoded provider response object.

	Returns:
	    List[Dict[str, Any]]: One sensor detail row for a dictionary payload, otherwise an empty
	        list.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://api.purpleair.com/v1'
	state.api_key = os.getenv( 'PURPLEAIR_API_KEY' )
	state.mode = 'sensors'
	state.endpoint = ''
	state.sensor_index = None
	state.nwlng = None
	state.nwlat = None
	state.selng = None
	state.selat = None
	state.location_type = 0
	state.max_age = 0
	state.modified_since = 0
	state.fields = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	if state.api_key:
		state.headers[ 'X-API-Key' ] = state.api_key
	try:
		if not isinstance( payload, dict ):
			return [ ]

		sensor = payload.get( 'sensor', { } ) or { }

		row = { 'Sensor Index': sensor.get( 'sensor_index', state.sensor_index ),
				'Name': sensor.get( 'name', '' ), 'Model': sensor.get( 'model', '' ),
				'Hardware': sensor.get( 'hardware', '' ),
				'PM2.5 Cf 1 A': sensor.get( 'pm2.5_cf_1_a', None ),
				'PM2.5 Cf 1 B': sensor.get( 'pm2.5_cf_1_b', None ),
				'Temperature': sensor.get( 'temperature', None ),
				'Humidity': sensor.get( 'humidity', None ),
				'Pressure': sensor.get( 'pressure', None ),
				'Latitude': sensor.get( 'latitude', None ),
				'Longitude': sensor.get( 'longitude', None ),
				'Last Seen': sensor.get( 'last_seen', None ),
				'Firmware Version': sensor.get( 'firmware_version', '' ),
				'RSSI': sensor.get( 'rssi', None ) }

		return [ row ]

	except Exception as e:
		raise
