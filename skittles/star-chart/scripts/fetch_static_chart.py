"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_static_chart.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_static_chart.py' company='Terry D. Eppler'>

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
    fetch_static_chart.py — StarChart skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch_static_chart( ra: float, dec: float, zoom: int=5, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, width: int=900, height: int=450, magnitude: float = 7.5 ) -> Dict[ str, Any ] | None:
	"""Construct a static chart image URL.

	Purpose:
	    Prepare a static image URL with coordinates, dimensions, magnitude threshold, imagery
	    source, and overlays without downloading the image.

	Args:
	    ra (float): Right ascension value passed to Sky-Map.
	    dec (float): Declination value passed to Sky-Map.
	    zoom (int): Map zoom level. Defaults to 5.
	    image_source (str): Sky imagery source identifier. Defaults to 'DSS2'.
	    show_grid (bool): Display the coordinate grid. Defaults to True.
	    show_lines (bool): Display constellation lines. Defaults to True.
	    show_boundaries (bool): Display constellation boundaries. Defaults to True.
	    show_const_names (bool): Display constellation names. Defaults to False.
	    width (int): Requested static image width in pixels. Defaults to 900.
	    height (int): Requested static image height in pixels. Defaults to 450.
	    magnitude (float): Requested stellar magnitude threshold. Defaults to 7.5.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, image parameters, and prepared image URL.

	Raises:
	    Exception: Raised when validation or URL construction fails.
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

	def flag( value: bool, invert: bool=False ) -> int:
		"""Encode a Sky-Map display flag.

		Purpose:
		    Return an integer flag based on the value's truthiness, reversing the mapping when
		    invert is enabled.

		Args:
		    value (bool): Display flag.
		    invert (bool): Reverse the numeric flag mapping. Defaults to False.

		Returns:
		    int: 1 for truthy values and 0 for falsey values, reversed when invert is enabled.

		Raises:
		    Exception: Raised when validation or flag conversion fails.
		"""
		try:

			throw_if( 'value', value )

			throw_if( 'invert', invert )

			if invert:
				return 0 if value else 1

			return 1 if value else 0
		except Exception as exc:
			raise

	try:
		throw_if( 'show_grid', show_grid )

		throw_if( 'show_lines', show_lines )

		throw_if( 'show_boundaries', show_boundaries )

		throw_if( 'show_const_names', show_const_names )

		state.mode = 'static_chart'
		state.ra = ra
		state.dec = dec
		state.zoom = zoom
		state.image_source = image_source
		state.show_grid = show_grid
		state.show_lines = show_lines
		state.show_boundaries = show_boundaries
		state.show_const_names = show_const_names
		state.width = width
		state.height = height
		state.magnitude = magnitude

		state.url = state.image_url
		state.params = { 'type': 'FULL', 'w': state.width, 'h': state.height, 'ra': state.ra,
				'de': state.dec, 'zoom': state.zoom, 'mag': state.magnitude,
				'show_grid': flag( state.show_grid ), 'grid_color': '404040',
				'grid_color_zero': '808080',
				'show_constellation_lines': flag( state.show_lines ),
				'show_constellation_boundaries': flag( state.show_boundaries ),
				'show_const_names': flag( state.show_const_names ),
				'img_source': state.image_source }

		image_link = requests.Request( 'GET', state.url, params=state.params ).prepare( ).url

		return { 'mode': state.mode, 'url': state.url, 'params': state.params,
				'image_url': image_link }

	except Exception as e:
		raise
