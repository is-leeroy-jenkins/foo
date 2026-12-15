"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                normalize_flights.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='normalize_flights.py' company='Terry D. Eppler'>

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
    normalize_flights.py — OpenSky skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
from typing import Any, Dict, Optional, Pattern, List, Tuple

def normalize_flights( payload: List[ Dict[ str, Any ] ] | None, mode: str ) -> Dict[ str, Any ] | None:
	"""Shape OpenSky flight records.

	Purpose:
	    Skip non-dictionary records and map provider fields to named keys for aircraft,
	    callsign, first and last seen times, estimated airports, distances and candidate counts.

	Args:
	    payload (List[Dict[str, Any]] | None): Decoded flight records or None.
	    mode (str): Operation label included in the result.

	Returns:
	    Dict[str, Any]: Mode, count, and normalized flight record dictionaries.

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
		items: List[ Dict[ str, Any ] ] = [ ]

		for row in payload or [ ]:
			if not isinstance( row, dict ):
				continue

			items.append( { 'icao24': row.get( 'icao24' ), 'first_seen': row.get(
				'firstSeen' ),
					'est_departure_airport': row.get( 'estDepartureAirport' ),
					'last_seen': row.get( 'lastSeen' ),
					'est_arrival_airport': row.get( 'estArrivalAirport' ),
					'callsign': row.get( 'callsign' ),
					'est_departure_airport_horiz_distance_m': row.get(
						'estDepartureAirportHorizDistance' ),
					'est_departure_airport_vert_distance_m': row.get(
						'estDepartureAirportVertDistance' ),
					'est_arrival_airport_horiz_distance_m': row.get(
						'estArrivalAirportHorizDistance' ),
					'est_arrival_airport_vert_distance_m': row.get(
						'estArrivalAirportVertDistance' ),
					'departure_airport_candidates_count': row.get(
						'departureAirportCandidatesCount' ),
					'arrival_airport_candidates_count': row.get(
						'arrivalAirportCandidatesCount' ), } )

		state.result = { 'mode': mode, 'count': len( items ), 'items': items, }

		return state.result

	except Exception as exc:
		raise
