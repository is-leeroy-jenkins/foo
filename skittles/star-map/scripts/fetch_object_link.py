"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_object_link.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_object_link.py' company='Terry D. Eppler'>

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
    fetch_object_link.py — StarMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import time
import urllib.parse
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

def fetch_object_link( name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an interactive object map page.

	Purpose:
	    Construct a named-object URL with marker and zoom options, issue a GET request, and
	    return metadata and an HTML preview.

	Args:
	    name (str): Nonblank astronomical object name.
	    zoom (int): Map zoom level. Defaults to 5.
	    box_color (str): Marker box color. Defaults to 'yellow'.
	    show_box (bool): Display the marker box. Defaults to True.
	    time (int): Request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, target, zoom, submitted parameters, interactive URL, HTTP status,
	        and first 2000 characters of HTML.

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
	state.base_url = 'https://www.sky-map.org/'
	state.snapshot_url = 'https://www.sky-map.org/snapshot'
	state.image_source = 'DSS2'
	state.object = None
	state.right_ascension = None
	state.declination = None
	state.box_color = 'yellow'
	state.show_box = True
	state.show_grid = True
	state.show_lines = True
	state.show_boundaries = True
	state.show_const_names = False
	state.zoom = 5
	state.params = { }
	state.timeout = 20
	state.headers = { }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[
			'Accept' ] = 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'

	def normalize( value: bool ) -> str:
		"""Encode a display flag.

		Purpose:
		    Convert a truthy value to the string '1' and a falsey value to '0' after checking for a
		    missing argument.

		Args:
		    value (bool): Display flag.

		Returns:
		    str: '1' or '0'.

		Raises:
		    Exception: Raised when validation or conversion fails.
		"""
		try:

			throw_if( 'value', value )

			return '1' if value else '0'
		except Exception as exc:
			raise

	try:
		throw_if( 'show_box', show_box )

		throw_if( 'name', name )

		state.object = name
		state.zoom = zoom
		state.box_color = box_color
		state.show_box = show_box

		throw_if( 'time', time )
		state.timeout = time

		state.params = { 'object': state.object, 'show_box': normalize( state.show_box ),
				'zoom': str( state.zoom ), 'box_color': state.box_color, 'box_width': '50',
				'box_height': '50', }

		interactive_url = f'{state.base_url}?{urllib.parse.urlencode( state.params )}'

		state.response = requests.get( url=state.base_url, params=state.params,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )

		return { 'mode': 'object_link', 'object': state.object, 'zoom': state.zoom,
				'params': state.params, 'interactive_url': interactive_url,
				'status_code': state.response.status_code,
				'html_preview': state.response.text[ : 2000 ], }

	except Exception as exc:
		raise
