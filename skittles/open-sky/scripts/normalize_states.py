"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                normalize_states.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='normalize_states.py' company='Terry D. Eppler'>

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
    normalize_states.py — OpenSky skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple

def normalize_states( payload: Dict[ str, Any ] | None ) -> Dict[ str, Any ] | None:
	"""Shape OpenSky aircraft state vectors.

	Purpose:
	    Map the first seventeen positional state-vector fields to named dictionary keys, trim
	    callsigns, use None for missing positions, and skip non-list entries. Additional
	    positional fields are not retained.

	Args:
	    payload (Dict[str, Any] | None): Decoded state response object or None.

	Returns:
	    Dict[str, Any]: Mode, provider snapshot time, count, and normalized state-vector
	        dictionaries.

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
	state.timeout = 20
	state.base_url = 'https://opensky-network.org/api'
	state.token_url = ('https://auth.opensky-network.org/auth/realms/opensky-network/'
	                  'protocol/openid-connect/token')
	state.client_id = os.getenv( 'OPENSKY_API_CLIENT_ID' )
	state.client_secret = os.getenv( 'OPENSKY_API_CLIENT_SECRET' ) or os.getenv( 'OPENSKY_API_CREDENTIALS' )
	state.access_token = None
	state.mode = 'states_bbox'
	state.endpoint = ''
	state.icao24 = ''
	state.airport = ''
	state.begin = None
	state.end = None
	state.time_value = None
	state.lamin = None
	state.lomin = None
	state.lamax = None
	state.lomax = None
	state.extended = False
	state.params = { }
	state.payload = None
	state.result = { }
	state.response = None
	state.url = None
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents, }
	try:
		states = [ ]
		if isinstance( payload, dict ):
			states = payload.get( 'states', [ ] ) or [ ]

		items: List[ Dict[ str, Any ] ] = [ ]
		for row in states:
			if not isinstance( row, list ):
				continue

			items.append( { 'icao24': row[ 0 ] if len( row ) > 0 else None, 'callsign': (
				str( row[ 1 ] ).strip( ) if len( row ) > 1 and row[ 1 ] is not None else None),
					'origin_country': row[ 2 ] if len( row ) > 2 else None,
					'time_position': row[ 3 ] if len( row ) > 3 else None,
					'last_contact': row[ 4 ] if len( row ) > 4 else None,
					'longitude': row[ 5 ] if len( row ) > 5 else None,
					'latitude': row[ 6 ] if len( row ) > 6 else None,
					'baro_altitude_m': row[ 7 ] if len( row ) > 7 else None,
					'on_ground': row[ 8 ] if len( row ) > 8 else None,
					'velocity_mps': row[ 9 ] if len( row ) > 9 else None,
					'true_track_deg': row[ 10 ] if len( row ) > 10 else None,
					'vertical_rate_mps': row[ 11 ] if len( row ) > 11 else None,
					'sensors': row[ 12 ] if len( row ) > 12 else None,
					'geo_altitude_m': row[ 13 ] if len( row ) > 13 else None,
					'squawk': row[ 14 ] if len( row ) > 14 else None,
					'spi': row[ 15 ] if len( row ) > 15 else None,
					'position_source': row[ 16 ] if len( row ) > 16 else None, } )

		state.result = { 'mode': 'states_bbox',
				'time': payload.get( 'time', None ) if isinstance( payload, dict ) else None,
				'count': len( items ), 'items': items, }

		return state.result

	except Exception as exc:
		raise
