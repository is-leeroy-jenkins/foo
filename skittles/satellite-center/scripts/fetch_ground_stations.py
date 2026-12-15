"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_ground_stations.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_ground_stations.py' company='Terry D. Eppler'>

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
    fetch_ground_stations.py — SatelliteCenter skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
from typing import Any, Dict, Optional, Pattern, List, Tuple
from sscws.sscws import SscWs

def fetch_ground_stations( ) -> Dict[ str, Any ] | None:
	"""Retrieve the ground-station inventory.

	Purpose:
	    Construct SscWs with the current user-agent and timeout, request ground-station metadata,
	    check the returned dictionary and status, and retain its GroundStation records.

	Returns:
	    Dict[str, Any]: Complete SSC ground-station response dictionary.

	Raises:
	    Exception: Raised when input validation, provider retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.ssc = None
	state.url = 'https://sscweb.gsfc.nasa.gov/WS/sscr/2'
	state.params = { }
	state.observatories = [ ]
	state.ground_stations = [ ]
	state.timeout = 20
	state.observatory_ids = ''
	state.start_time = ''
	state.end_time = ''
	state.coordinate_systems = 'gse'
	state.resolution_factor = 1
	state.request_url = ''
	state.headers = { }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'
	try:
		state.ssc = SscWs( user_agent=state.agents, timeout=state.timeout )
		state.result = state.ssc.get_ground_stations( )
		if not isinstance( state.result, dict ):
			raise ValueError( 'SSC ground stations response must be a dictionary.' )
		if state.result.get( 'HttpStatus', 200 ) != 200:
			raise ValueError( state.result.get( 'ErrorMessage',
				state.result.get( 'HttpText', 'SSC ground stations request failed.' ) ) )
		state.ground_stations = state.result.get( 'GroundStation', [ ] )
		return state.result
	except Exception as exc:
		raise
