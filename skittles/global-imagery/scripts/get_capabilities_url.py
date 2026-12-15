"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                get_capabilities_url.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='get_capabilities_url.py' company='Terry D. Eppler'>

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
    get_capabilities_url.py — GlobalImagery skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import re
import urllib.parse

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

def get_capabilities_url( projection: str='epsg4326', quality: str='best', version: str='1.1.1' ) -> str:
	"""Build a WMS capabilities URL.

	Purpose:
	    Validate projection, quality and version, then assemble the GetCapabilities query
	    without issuing a request.

	Args:
	    projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
	        normalized. Defaults to 'epsg4326'.
	    quality (str): Nonblank service quality identifier containing lowercase letters, digits,
	        underscores, or hyphens. Defaults to 'best'.
	    version (str): WMS version 1.1.1 or 1.3.0. Defaults to '1.1.1'.

	Returns:
	    str: Complete URL for the GetCapabilities operation.

	Raises:
	    Exception: Raised when input validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'NASA_API_KEY' )
	state.mode = None
	state.layer = ''
	state.image_date = ''
	state.bbox = None
	state.projection = 'epsg4326'
	state.quality = 'best'
	state.version = '1.1.1'
	state.image_format = 'image/png'
	state.transparent = True
	state.width = 1200
	state.height = 600
	state.wms_url = ''
	state.epsg = 'EPSG:4326'
	state.url = 'https://gibs.earthdata.nasa.gov/wms'
	state.file_path = None
	state.longitude = None
	state.latitude = None
	state.coordinates = None
	state.fetcher = None
	state.calendar_date = None
	state.julian_date = None
	state.sidereal_time = None
	state.local_time = None
	state.utc_time = None
	state.params = { }
	state.response = None
	state.result = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { }
	state.headers[ 'User-Agent' ] = state.agents
	state.era = None
	state.year = None
	state.month = None
	state.day = None
	try:
		throw_if( 'projection', projection )
		state.projection = projection.strip( ).lower( ).replace( ':', '' )
		throw_if( 'quality', quality )
		state.quality = quality
		throw_if( 'version', version )
		state.version = version
		if state.projection not in ( 'epsg4326', 'epsg3857', 'epsg3413', 'epsg3031' ):
			raise ValueError( 'Unsupported NASA GIBS WMS projection.' )
		if not re.fullmatch( r'[a-z0-9_-]+', state.quality ):
			raise ValueError( 'Invalid NASA GIBS service quality identifier.' )
		if state.version not in ( '1.1.1', '1.3.0' ):
			raise ValueError( 'GIBS WMS version must be 1.1.1 or 1.3.0.' )
		state.wms_url = (f'https://gibs.earthdata.nasa.gov/wms/'
			f'{state.projection}/{state.quality}/wms.cgi')
		state.params = { 'SERVICE': 'WMS', 'REQUEST': 'GetCapabilities',
			'VERSION': state.version }
		return f'{state.wms_url}?{urllib.parse.urlencode( state.params )}'

	except Exception as e:
		raise
