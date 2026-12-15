"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                search_object.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='search_object.py' company='Terry D. Eppler'>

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
    search_object.py — StarChart skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import time
import xml.etree.ElementTree as ET
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests

def throw_if( name: str, value: object ) -> None:
	"""Throw if.

	Purpose:
	    Validates that a required argument contains a usable value so failures occur before
	    provider, filesystem, or parsing work begins.

	Args:
	    name (str): Argument name included in validation error messages.
	    value (object): Candidate value to validate or normalize.

	Returns:
	    None: This method updates instance state or validates input and does not return a value.

	Raises:
	    ValueError: Raised when the method cannot satisfy its documented value requirement.
	"""
	if value is None:
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	
	if isinstance( value, str ) and not value.strip( ):
		raise ValueError( f'Argument "{name}" cannot be empty!' )
	
	if isinstance( value, (list, tuple, dict, set) ) and len( value ) == 0:
		raise ValueError( f'Argument "{name}" cannot be empty!' )

def search_object( name: str, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search for an astronomical object.

	Purpose:
	    Request the XML search endpoint, parse status and star metadata, and retain returned
	    coordinates when a star element exists.

	Args:
	    name (str): Nonblank astronomical object name.
	    time (int): Request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Search mode, endpoint, parameters, status, verbiage, and object metadata
	        or an empty data dictionary.

	Raises:
	    Exception: Raised when argument validation, provider retrieval, or response processing
	        fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.headers = { }
	state.search_url = 'https://server1.sky-map.org/search'
	state.link_url = 'https://www.sky-map.org/'
	state.image_url = 'https://server2.sky-map.org/map'
	state.url = None
	state.params = { }
	state.mode = 'object_chart'
	state.query = ''
	state.ra = 0.0
	state.dec = 0.0
	state.zoom = 5
	state.image_source = 'DSS2'
	state.box_color = 'yellow'
	state.show_box = True
	state.show_grid = True
	state.show_lines = True
	state.show_boundaries = True
	state.show_const_names = False
	state.width = 900
	state.height = 450
	state.magnitude = 7.5
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents
	try:


		throw_if( 'name', name )

		throw_if( 'time', time )

		state.query = name
		state.timeout = time
		state.url = state.search_url
		state.params = { 'star': state.query }

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		root = ET.fromstring( state.response.text )
		status = root.findtext( 'status', default='' )
		verbiage = root.findtext( 'verbiage', default='' )
		star = root.find( 'star' )

		if star is None:
			return { 'mode': 'object_search', 'url': state.url, 'params': state.params,
					'status': status, 'verbiage': verbiage, 'data': { } }

		result = { 'id': star.attrib.get( 'id', '' ),
				'catalog_id': star.findtext( 'catId', default='' ),
				'constellation': star.findtext( 'constellation', default='' ),
				'ra': float( star.findtext( 'ra', default='0' ) ),
				'dec': float( star.findtext( 'de', default='0' ) ),
				'magnitude': star.findtext( 'mag', default='' ) }

		state.ra = result[ 'ra' ]
		state.dec = result[ 'dec' ]

		return { 'mode': 'object_search', 'url': state.url, 'params': state.params,
				'status': status, 'verbiage': verbiage, 'data': result }

	except Exception as e:
		raise
