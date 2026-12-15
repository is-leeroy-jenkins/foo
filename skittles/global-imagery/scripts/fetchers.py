'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetchers.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="fetchers.py" company="Terry D. Eppler">

	     fetchers.py
	     Copyright ©  2022  Terry Eppler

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
    fetchers.py
  </summary>
  ******************************************************************************************
'''
from __future__ import annotations

import datetime as dt
import re
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response


if __package__:
	from . import config as cfg
	from .boogr import Error, Logger
	from .core import Result
else:
	import config as cfg
	from boogr import Error, Logger
	from core import Result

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

class Fetcher:
	"""Shared retrieval contract and request state.

	Purpose:
	    Defines the common instance state for Foo retrieval adapters. Subclasses implement the fetch operation and determine the concrete result format.

	Attributes:
	    timeout (Optional[int]): Request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest resource URL.
	    result (Optional[Result]): Base retrieval result; concrete adapters may use other formats.
	    query (Optional[str]): Latest search or provider query.
	"""
	timeout: Optional[ int ]
	headers: Optional[ Dict[ str, Any ] ]
	response: Optional[ Response ]
	url: Optional[ str ]
	result: Optional[ Result ]
	query: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize shared retrieval state.

		Purpose:
		    Set timeout, headers, response, URL, result, and query to None without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		self.timeout = None
		self.headers = None
		self.response = None
		self.url = None
		self.result = None
		self.query = None
	
	def __dir__( self ) -> list[ str ]:
		"""Return exposed base member names.

		Purpose:
		    Provide the explicit member list used by dir() for the base retrieval adapter.

		Returns:
		    list[str]: Timeout, headers, response, URL, result, query, and fetch member names.
		"""
		return [ 'timeout', 'headers', 'response', 'url', 'result', 'query', 'fetch' ]
	
	def fetch( self, query: str, url: str, time: int=10 ) -> Result | None:
		"""Define the subclass retrieval contract.

		Purpose:
		    Provide the base method signature for retrieval adapters. This implementation always raises NotImplementedError and issues no request.

		Args:
		    query (str): Search text or provider query.
		    url (str): Target resource URL.
		    time (int): Requested timeout in seconds. Defaults to 10.

		Returns:
		    Result | None: Declared subclass result contract; the base method never returns.

		Raises:
		    NotImplementedError: Always raised because subclasses must implement retrieval.
		"""
		raise NotImplementedError( 'Must be implemented by a subclass.' )

class GlobalImagery( Fetcher ):
	"""NASA GIBS Web Map Service imagery adapter.

	Purpose:
	    Construct WMS GetCapabilities and GetMap URLs, account for WMS version and projection
	    axis ordering, and retrieve image files with request and output metadata.

	Attributes:
	    api_key (Optional[str]): Provider API key loaded from configuration.
	    mode (Optional[str]): Selected retrieval operation.
	    layer (str): Selected WMS layer identifier.
	    image_date (str): WMS TIME parameter.
	    bbox (Optional[Tuple[float, float, float, float]]): West, south, east, north bounding
	        coordinates.
	    projection (str): Normalized GIBS projection identifier.
	    quality (str): GIBS service quality identifier.
	    version (str): Selected WMS protocol version.
	    image_format (str): Requested image MIME type.
	    transparent (bool): Requested background transparency.
	    width (int): Image width in pixels.
	    height (int): Image height in pixels.
	    wms_url (str): Projection-specific WMS service URL.
	    epsg (str): EPSG coordinate reference identifier.
	    url (Optional[str]): Latest endpoint or request URL.
	    file_path (Optional[str]): Path of the downloaded image file.
	    longitude (Optional[float]): Reserved longitude state, initialized to None.
	    latitude (Optional[float]): Reserved latitude state, initialized to None.
	    coordinates (Optional[Tuple[float, float]]): Reserved coordinate pair, initialized to
	        None.
	    fetcher (Any): Reserved fetcher reference, initialized to None.
	    calendar_date (Optional[dt.datetime]): Reserved calendar date, initialized to None.
	    julian_date (Optional[float]): Reserved Julian date, initialized to None.
	    sidereal_time (Optional[str]): Reserved sidereal time, initialized to None.
	    local_time (Optional[dt.time]): Reserved local time, initialized to None.
	    utc_time (Optional[dt.time]): Reserved UTC time, initialized to None.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    response (Optional[Response]): Latest HTTP response.
	    result (Optional[Dict[str, Any]]): Latest downloaded image metadata.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    era (Optional[str]): Reserved era, initialized to None.
	    year (Optional[str]): Reserved year, initialized to None.
	    month (Optional[str]): Reserved month, initialized to None.
	    day (Optional[str]): Reserved day, initialized to None.
	"""
	file_path: Optional[ str ]
	api_key: Optional[ str ]
	url: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	coordinates: Optional[ Tuple[ float, float ] ]
	calendar_date: Optional[ dt.datetime ]
	julian_date: Optional[ float ]
	sidereal_time: Optional[ str ]
	utc_time: Optional[ dt.time ]
	local_time: Optional[ dt.time ]
	params: Optional[ Dict[ str, Any ] ]
	era: Optional[ str ]
	year: Optional[ str ]
	month: Optional[ str ]
	day: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider configuration.

		Purpose:
		    Initialize GIBS service defaults, including EPSG:4326, best quality, WMS 1.1.1, PNG
		    output, transparency, and a 1200 by 600 image size.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.NASA_API_KEY
		self.mode = None
		self.layer = ''
		self.image_date = ''
		self.bbox = None
		self.projection = 'epsg4326'
		self.quality = 'best'
		self.version = '1.1.1'
		self.image_format = 'image/png'
		self.transparent = True
		self.width = 1200
		self.height = 600
		self.wms_url = ''
		self.epsg = 'EPSG:4326'
		self.url = 'https://gibs.earthdata.nasa.gov/wms'
		self.file_path = None
		self.longitude = None
		self.latitude = None
		self.coordinates = None
		self.fetcher = None
		self.calendar_date = None
		self.julian_date = None
		self.sidereal_time = None
		self.local_time = None
		self.utc_time = None
		self.params = { }
		self.response = None
		self.result = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { }
		self.headers[ 'User-Agent' ] = self.agents
		self.era = None
		self.year = None
		self.month = None
		self.day = None
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'file_path', 'api_key', 'url', 'latitude', 'longitude', 'coordinates',
				'calendar_date', 'julian_date', 'sidereal_time', 'utc_time', 'local_time',
				'params', 'response', 'result', 'mode', 'timeout', 'headers',
				'layer', 'image_date', 'bbox', 'projection', 'quality', 'version',
				'image_format', 'transparent', 'width', 'height', 'wms_url', 'epsg',
				'get_capabilities_url', 'build_wms_url', 'fetch_wms_map', 'fetch_map_services',
				'fetch_mercator_map', 'create_schema' ]
	
	def get_capabilities_url( self, projection: str='epsg4326', quality: str='best',
			version: str='1.1.1' ) -> str:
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
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'projection', projection )
			self.projection = projection.strip( ).lower( ).replace( ':', '' )
			throw_if( 'quality', quality )
			self.quality = quality
			throw_if( 'version', version )
			self.version = version
			if self.projection not in ( 'epsg4326', 'epsg3857', 'epsg3413', 'epsg3031' ):
				raise ValueError( 'Unsupported NASA GIBS WMS projection.' )
			if not re.fullmatch( r'[a-z0-9_-]+', self.quality ):
				raise ValueError( 'Invalid NASA GIBS service quality identifier.' )
			if self.version not in ( '1.1.1', '1.3.0' ):
				raise ValueError( 'GIBS WMS version must be 1.1.1 or 1.3.0.' )
			self.wms_url = (f'https://gibs.earthdata.nasa.gov/wms/'
				f'{self.projection}/{self.quality}/wms.cgi')
			self.params = { 'SERVICE': 'WMS', 'REQUEST': 'GetCapabilities',
				'VERSION': self.version }
			return f'{self.wms_url}?{urllib.parse.urlencode( self.params )}'

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = "get_capabilities_url( self, projection: str='epsg4326', quality: str='best', version: str='1.1.1' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def build_wms_url( self, layer: str, image_date: str,
			bbox: Tuple[ float, float, float, float ], width: int=1200,
			height: int=600, projection: str='epsg4326', quality: str='best',
			image_format: str='image/png', transparent: bool=True, version: str='1.1.1' ) -> str:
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
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'layer', layer )
			throw_if( 'image_date', image_date )
			throw_if( 'bbox', bbox )
			self.layer = layer
			self.image_date = image_date
			throw_if( 'projection', projection )
			self.projection = projection.strip( ).lower( ).replace( ':', '' )
			throw_if( 'quality', quality )
			self.quality = quality
			throw_if( 'version', version )
			self.version = version
			throw_if( 'image_format', image_format )
			self.image_format = image_format
			throw_if( 'width', width )
			self.width = width
			throw_if( 'height', height )
			self.height = height
			throw_if( 'transparent', transparent )
			self.transparent = transparent
			if self.projection not in ( 'epsg4326', 'epsg3857', 'epsg3413', 'epsg3031' ):
				raise ValueError( 'Unsupported NASA GIBS WMS projection.' )
			if not re.fullmatch( r'[a-z0-9_-]+', self.quality ):
				raise ValueError( 'Invalid NASA GIBS service quality identifier.' )
			if self.version not in ( '1.1.1', '1.3.0' ):
				raise ValueError( 'GIBS WMS version must be 1.1.1 or 1.3.0.' )
			if len( bbox ) != 4:
				raise ValueError( 'bbox must contain west, south, east, north.' )
			self.bbox = bbox
			if not all( float( '-inf' ) < value < float( 'inf' ) for value in self.bbox ):
				raise ValueError( 'bbox coordinates must be finite.' )
			west, south, east, north = self.bbox
			if west >= east or south >= north:
				raise ValueError( 'bbox bounds must increase from west to east and south to north.' )
			if self.width < 1 or self.height < 1:
				raise ValueError( 'width and height must be positive.' )
			if self.image_format not in ( 'image/png', 'image/jpeg' ):
				raise ValueError( 'GIBS WMS image_format must be image/png or image/jpeg.' )
			if not re.fullmatch( r'[A-Za-z0-9_,-]+', self.layer ):
				raise ValueError( 'Invalid WMS layer identifier.' )
			if not isinstance( self.transparent, bool ):
				raise ValueError( 'transparent must be a boolean.' )
			self.wms_url = (f'https://gibs.earthdata.nasa.gov/wms/'
				f'{self.projection}/{self.quality}/wms.cgi')
			self.epsg = f'EPSG:{self.projection[ 4: ]}'
			self.params = { 'SERVICE': 'WMS', 'VERSION': self.version,
				'REQUEST': 'GetMap', 'LAYERS': self.layer, 'STYLES': '',
				'FORMAT': self.image_format,
				'TRANSPARENT': str( self.transparent ).lower( ),
				'WIDTH': self.width, 'HEIGHT': self.height, 'TIME': self.image_date }
			if self.version == '1.3.0':
				self.params[ 'CRS' ] = self.epsg
				if self.projection == 'epsg4326':
					self.params[ 'BBOX' ] = f'{south},{west},{north},{east}'
				else:
					self.params[ 'BBOX' ] = f'{west},{south},{east},{north}'
			else:
				self.params[ 'SRS' ] = self.epsg
				self.params[ 'BBOX' ] = f'{west},{south},{east},{north}'
			return f'{self.wms_url}?{urllib.parse.urlencode( self.params )}'

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = "build_wms_url( self, layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, version: str='1.1.1' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def fetch_wms_map( self, layer: str, image_date: str,
			bbox: Tuple[ float, float, float, float ], width: int=1200,
			height: int=600, projection: str='epsg4326', quality: str='best',
			image_format: str='image/png', transparent: bool=True,
			output_dir: str='python-examples', output_name: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'layer', layer )
			throw_if( 'image_date', image_date )
			throw_if( 'bbox', bbox )
			self.layer = layer
			self.image_date = image_date
			self.bbox = bbox
			self.mode = 'wms_map'

			throw_if( 'time', time )
			self.timeout = time
			self.url = self.build_wms_url( layer=self.layer, image_date=self.image_date,
				bbox=self.bbox,
				width=width, height=height, projection=projection, quality=quality,
				image_format=image_format, transparent=transparent )
			
			directory = Path( output_dir or 'python-examples' )
			directory.mkdir( parents=True, exist_ok=True )
			if output_name:
				filename = output_name
			else:
				safe_layer = re.sub( r'[^A-Za-z0-9_\-]+', '_', self.layer )
				safe_date = re.sub( r'[^0-9\-]+', '_', self.image_date )
				extension = '.jpg' if self.image_format == 'image/jpeg' else '.png'
				filename = f'{safe_layer}_{safe_date}{extension}'
			
			self.file_path = str( directory / filename )
			self.response = requests.get( url=self.url, headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			content_type = self.response.headers.get( 'Content-Type', '' )
			if 'image' not in content_type.lower( ):
				message = ('NASA GIBS did not return an image. '
				           f'Content-Type: {content_type}. '
				           f'Response preview: {self.response.text[ :500 ]}')
				raise ValueError( message )
			
			Path( self.file_path ).write_bytes( self.response.content )
			
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'image_path': self.file_path, 'content_type': content_type,
					'status_code': self.response.status_code, 'bytes': len(
						self.response.content ),
					'layer': self.layer, 'image_date': self.image_date,
					'bbox': { 'west': self.bbox[ 0 ], 'south': self.bbox[ 1 ],
							'east': self.bbox[ 2 ], 'north': self.bbox[ 3 ] },
					'summary': { 'rows': 1, 'columns': 8,
							'description': 'NASA GIBS WMS image written to disk.' } }
			
			return self.result
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = "fetch_wms_map( self, layer: str, image_date: str, bbox: Tuple[ float, float, float, float ], width: int=1200, height: int=600, projection: str='epsg4326', quality: str='best', image_format: str='image/png', transparent: bool=True, output_dir: str='python-examples', output_name: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_map_services( self ) -> Dict[ str, Any ] | None:
		"""Download the predefined global MODIS image.

		Purpose:
		    Request the global MODIS Terra true-color image for 2021-09-21 in EPSG:4326 at 1200 by
		    600 pixels and save the PNG in python-examples.

		Returns:
		    Dict[str, Any]: Image path, URL, request parameters, content type, HTTP status, byte
		        count, layer, date, bounds, and summary.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			return self.fetch_wms_map( layer='MODIS_Terra_CorrectedReflectance_TrueColor',
				image_date='2021-09-21', bbox=( -180.0, -90.0, 180.0, 90.0), width=1200,
				height=600, projection='epsg4326', quality='best', image_format='image/png',
				transparent=True, output_dir='python-examples',
				output_name='MODIS_Terra_CorrectedReflectance_TrueColor.png', time=20 )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = 'fetch_map_services( self ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_mercator_map( self, ccrs=None ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			return self.fetch_wms_map(
				layer='Landsat_WELD_CorrectedReflectance_Bands157_Global_Annual',
				image_date='2000-12-01',
				bbox=( -8000000.0, -8000000.0, 8000000.0, 8000000.0), width=600, height=600,
				projection='epsg3857', quality='best', image_format='image/png', transparent=True,
				output_dir='python-examples',
				output_name='Landsat_WELD_CorrectedReflectance_Bands157_Global_Annual.png',
				time=20 )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = 'fetch_mercator_map( self, ccrs=None ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible function description with object parameter properties and
		    required argument names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Nonempty parameter-property definitions.
		    required (list[str] | None): Required argument names; None selects all property names.

		Returns:
		    Dict[str, Any]: Function name, service-qualified description, and nested parameter
		        schema.

		Raises:
		    Error: Raised when validation or schema construction fails.
		"""
		try:
			throw_if( 'function', function )
			throw_if( 'tool', tool )
			throw_if( 'description', description )
			throw_if( 'parameters', parameters )
			
			if not isinstance( parameters, dict ):
				raise ValueError( 'parameters must be a dict of parameter schema definitions.' )
			
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': f'{description.strip( )} This function uses the '
					               f'{tool.strip( )} '
					               f'service.',
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GlobalImagery'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
