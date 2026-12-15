"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_snapshot.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_snapshot.py' company='Terry D. Eppler'>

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
    fetch_snapshot.py — StarMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import re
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

def fetch_snapshot( ra: float, dec: float, zoom: int=10, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve snapshot image links.

	Purpose:
	    Request the coordinate-centered snapshot page, extract image-format links, and prefer
	    PNG over JPEG without downloading the linked images.

	Args:
	    ra (float): Right ascension value passed to Sky-Map.
	    dec (float): Declination value passed to Sky-Map.
	    zoom (int): Map zoom level. Defaults to 10.
	    image_source (str): Sky imagery source identifier. Defaults to 'DSS2'.
	    show_grid (bool): Display the coordinate grid. Defaults to True.
	    show_lines (bool): Display constellation lines. Defaults to True.
	    show_boundaries (bool): Display constellation boundaries. Defaults to True.
	    show_const_names (bool): Display constellation names. Defaults to False.
	    time (int): Request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Coordinates, zoom, imagery source, parameters, snapshot page URL, image
	        links, preferred image URL, HTTP status, and HTML preview.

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

	def extract_links( html: str, base_url: str ) -> Dict[ str, str ]:
		"""Extract image-format links from HTML.

		Purpose:
		    Match anchor elements labeled JPEG, PNG, GIF, BMP, or TIFF, resolve their references
		    against the base URL, and retain the last link for each lowercase format.

		Args:
		    html (str): Snapshot HTML; empty or non-string content returns no links.
		    base_url (str): Base URL for relative references.

		Returns:
		    Dict[str, str]: Image-format labels mapped to resolved URLs.

		Raises:
		    Exception: Raised when link extraction fails.
		"""
		try:
			links: Dict[ str, str ] = { }
			if not html or not isinstance( html, str ):
				return links

			pattern = re.compile( r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>\s*('
			                      r'jpeg|png|gif|bmp|tiff)\s*</a>', flags=re.IGNORECASE )

			for match in pattern.finditer( html ):
				href = match.group( 1 )
				label = match.group( 2 ).lower( )
				links[ label ] = urllib.parse.urljoin( base_url, href )

			return links

		except Exception as exc:
			raise

	try:
		throw_if( 'show_grid', show_grid )

		throw_if( 'show_lines', show_lines )

		throw_if( 'show_boundaries', show_boundaries )

		throw_if( 'show_const_names', show_const_names )

		throw_if( 'ra', ra )
		throw_if( 'dec', dec )

		state.right_ascension = ra
		state.declination = dec
		state.zoom = zoom
		state.image_source = image_source
		state.show_grid = show_grid
		state.show_lines = show_lines
		state.show_boundaries = show_boundaries
		state.show_const_names = show_const_names

		throw_if( 'time', time )
		state.timeout = time

		state.params = { 'ra': f'{state.right_ascension}', 'de': f'{state.declination}',
				'zoom': str( state.zoom ), 'img_source': state.image_source,
				'show_grid': normalize( state.show_grid ),
				'show_constellation_lines': normalize( state.show_lines ),
				'show_constellation_boundaries': normalize( state.show_boundaries ),
				'show_const_names': normalize( state.show_const_names ), }

		page_url = f'{state.snapshot_url}?{urllib.parse.urlencode( state.params )}'

		state.response = requests.get( url=state.snapshot_url, params=state.params,
			headers=state.headers, timeout=state.timeout )
		state.response.raise_for_status( )

		image_links = extract_links( html=state.response.text, base_url=state.snapshot_url )

		return { 'mode': 'snapshot', 'ra': state.right_ascension, 'dec': state.declination,
				'zoom': state.zoom, 'image_source': state.image_source, 'params': state.params,
				'snapshot_page_url': page_url, 'image_links': image_links,
				'preferred_image_url': image_links.get( 'png' ) or image_links.get( 'jpeg',
					'' ),
				'status_code': state.response.status_code,
				'html_preview': state.response.text[ : 2000 ], }

	except Exception as exc:
		raise
