"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_mercator_map.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_mercator_map.py' company='Terry D. Eppler'>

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
    fetch_mercator_map.py — GlobalImagery skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import re
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response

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

def fetch_mercator_map( ccrs=None ) -> Dict[ str, Any ] | None:
	"""Download the predefined Mercator Landsat image.

	Purpose:
	    Request the Landsat WELD annual reflectance image for 2000-12-01 in EPSG:3857 at 600 by
	    600 pixels and save the PNG in python-examples.

	Args:
	    ccrs (Any): Reserved compatibility argument; unused. Defaults to None.

	Returns:
	    Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
	        count, layer, date, bounds, and summary.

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

	def fetch_wms_map( layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, output_dir: str='python-examples', output_name: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Download a GIBS map image.

		Purpose:
		    Construct a GetMap URL using the builder's default WMS version, create the output
		    directory, request the image, require an image content type, and write the response
		    bytes to disk.

		Args:
		    layer (str): Nonblank WMS layer identifier using letters, digits, underscores, commas,
		        or hyphens.
		    image_date (str): Nonblank imagery time value passed to the WMS TIME parameter.
		    bbox (Tuple[float, float, float, float]): Finite west, south, east, north bounds in the
		        selected projection, with increasing axes.
		    width (int): Positive image width in pixels. Defaults to 1200.
		    height (int): Positive image height in pixels. Defaults to 600.
		    projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
		        normalized. Defaults to 'epsg4326'.
		    quality (str): Nonblank service quality identifier containing lowercase letters, digits,
		        underscores, or hyphens. Defaults to 'best'.
		    image_format (str): image/png or image/jpeg. Defaults to 'image/png'.
		    transparent (bool): Request a transparent background. Defaults to True.
		    output_dir (str): Destination directory. Defaults to 'python-examples'; a blank value
		        uses the same directory.
		    output_name (str): Destination filename. Defaults to an empty string, generating a
		        layer-and-date filename.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
		        count, layer, date, bounds, and summary.

		Raises:
		    Exception: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'layer', layer )
			throw_if( 'image_date', image_date )
			throw_if( 'bbox', bbox )
			state.layer = layer
			state.image_date = image_date
			state.bbox = bbox
			state.mode = 'wms_map'

			throw_if( 'time', time )
			state.timeout = time
			state.url = build_wms_url( layer=state.layer, image_date=state.image_date,
				bbox=state.bbox,
				width=width, height=height, projection=projection, quality=quality,
				image_format=image_format, transparent=transparent )

			directory = Path( output_dir or 'python-examples' )
			directory.mkdir( parents=True, exist_ok=True )
			if output_name:
				filename = output_name
			else:
				safe_layer = re.sub( r'[^A-Za-z0-9_\-]+', '_', state.layer )
				safe_date = re.sub( r'[^0-9\-]+', '_', state.image_date )
				extension = '.jpg' if state.image_format == 'image/jpeg' else '.png'
				filename = f'{safe_layer}_{safe_date}{extension}'

			state.file_path = str( directory / filename )
			state.response = requests.get( url=state.url, headers=state.headers, timeout=state.timeout )
			state.response.raise_for_status( )
			content_type = state.response.headers.get( 'Content-Type', '' )
			if 'image' not in content_type.lower( ):
				message = ('NASA GIBS did not return an image. '
				           f'Content-Type: {content_type}. '
				           f'Response preview: {state.response.text[ :500 ]}')
				raise ValueError( message )

			Path( state.file_path ).write_bytes( state.response.content )

			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'image_path': state.file_path, 'content_type': content_type,
					'status_code': state.response.status_code, 'bytes': len(
						state.response.content ),
					'layer': state.layer, 'image_date': state.image_date,
					'bbox': { 'west': state.bbox[ 0 ], 'south': state.bbox[ 1 ],
							'east': state.bbox[ 2 ], 'north': state.bbox[ 3 ] },
					'summary': { 'rows': 1, 'columns': 8,
							'description': 'NASA GIBS WMS image written to disk.' } }

			return state.result
		except Exception as e:
			raise

	def build_wms_url( layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, version: str='1.1.1' ) -> str:
		"""Build a WMS map URL.

		Purpose:
		    Validate bounds, dimensions, projection, layer, format and transparency; use CRS and
		    latitude-first EPSG:4326 bounds for WMS 1.3.0, otherwise the applicable SRS or CRS
		    ordering.

		Args:
		    layer (str): Nonblank WMS layer identifier using letters, digits, underscores, commas,
		        or hyphens.
		    image_date (str): Nonblank imagery time value passed to the WMS TIME parameter.
		    bbox (Tuple[float, float, float, float]): Finite west, south, east, north bounds in the
		        selected projection, with increasing axes.
		    width (int): Positive image width in pixels. Defaults to 1200.
		    height (int): Positive image height in pixels. Defaults to 600.
		    projection (str): epsg4326, epsg3857, epsg3413, or epsg3031; case and colon are
		        normalized. Defaults to 'epsg4326'.
		    quality (str): Nonblank service quality identifier containing lowercase letters, digits,
		        underscores, or hyphens. Defaults to 'best'.
		    image_format (str): image/png or image/jpeg. Defaults to 'image/png'.
		    transparent (bool): Request a transparent background. Defaults to True.
		    version (str): WMS version 1.1.1 or 1.3.0. Defaults to '1.1.1'.

		Returns:
		    str: Complete URL for the GetMap operation.

		Raises:
		    Exception: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'layer', layer )
			throw_if( 'image_date', image_date )
			throw_if( 'bbox', bbox )
			state.layer = layer
			state.image_date = image_date
			throw_if( 'projection', projection )
			state.projection = projection.strip( ).lower( ).replace( ':', '' )
			throw_if( 'quality', quality )
			state.quality = quality
			throw_if( 'version', version )
			state.version = version
			throw_if( 'image_format', image_format )
			state.image_format = image_format
			throw_if( 'width', width )
			state.width = width
			throw_if( 'height', height )
			state.height = height
			throw_if( 'transparent', transparent )
			state.transparent = transparent
			if state.projection not in ( 'epsg4326', 'epsg3857', 'epsg3413', 'epsg3031' ):
				raise ValueError( 'Unsupported NASA GIBS WMS projection.' )
			if not re.fullmatch( r'[a-z0-9_-]+', state.quality ):
				raise ValueError( 'Invalid NASA GIBS service quality identifier.' )
			if state.version not in ( '1.1.1', '1.3.0' ):
				raise ValueError( 'GIBS WMS version must be 1.1.1 or 1.3.0.' )
			if len( bbox ) != 4:
				raise ValueError( 'bbox must contain west, south, east, north.' )
			state.bbox = bbox
			if not all( float( '-inf' ) < value < float( 'inf' ) for value in state.bbox ):
				raise ValueError( 'bbox coordinates must be finite.' )
			west, south, east, north = state.bbox
			if west >= east or south >= north:
				raise ValueError( 'bbox bounds must increase from west to east and south to north.' )
			if state.width < 1 or state.height < 1:
				raise ValueError( 'width and height must be positive.' )
			if state.image_format not in ( 'image/png', 'image/jpeg' ):
				raise ValueError( 'GIBS WMS image_format must be image/png or image/jpeg.' )
			if not re.fullmatch( r'[A-Za-z0-9_,-]+', state.layer ):
				raise ValueError( 'Invalid WMS layer identifier.' )
			if not isinstance( state.transparent, bool ):
				raise ValueError( 'transparent must be a boolean.' )
			state.wms_url = (f'https://gibs.earthdata.nasa.gov/wms/'
				f'{state.projection}/{state.quality}/wms.cgi')
			state.epsg = f'EPSG:{state.projection[ 4: ]}'
			state.params = { 'SERVICE': 'WMS', 'VERSION': state.version,
				'REQUEST': 'GetMap', 'LAYERS': state.layer, 'STYLES': '',
				'FORMAT': state.image_format,
				'TRANSPARENT': str( state.transparent ).lower( ),
				'WIDTH': state.width, 'HEIGHT': state.height, 'TIME': state.image_date }
			if state.version == '1.3.0':
				state.params[ 'CRS' ] = state.epsg
				if state.projection == 'epsg4326':
					state.params[ 'BBOX' ] = f'{south},{west},{north},{east}'
				else:
					state.params[ 'BBOX' ] = f'{west},{south},{east},{north}'
			else:
				state.params[ 'SRS' ] = state.epsg
				state.params[ 'BBOX' ] = f'{west},{south},{east},{north}'
			return f'{state.wms_url}?{urllib.parse.urlencode( state.params )}'

		except Exception as e:
			raise

	try:
		return fetch_wms_map(
			layer='Landsat_WELD_CorrectedReflectance_Bands157_Global_Annual',
			image_date='2000-12-01',
			bbox=( -8000000.0, -8000000.0, 8000000.0, 8000000.0), width=600, height=600,
			projection='epsg3857', quality='best', image_format='image/png', transparent=True,
			output_dir='python-examples',
			output_name='Landsat_WELD_CorrectedReflectance_Bands157_Global_Annual.png',
			time=20 )

	except Exception as e:
		raise
