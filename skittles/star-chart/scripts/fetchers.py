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

import time
import xml.etree.ElementTree as ET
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

class StarChart( Fetcher ):
	"""Sky-Map object search and chart URL adapter.

	Purpose:
	    Resolve named astronomical objects through the XML search endpoint and construct
	    interactive or static chart URLs with configurable imagery and overlays.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    search_url (Optional[str]): Sky-Map XML object-search endpoint.
	    link_url (Optional[str]): Interactive chart base URL.
	    image_url (Optional[str]): Static chart image endpoint.
	    url (Optional[str]): Latest endpoint URL.
	    params (Optional[Dict[str, Any]]): Latest provider request parameters.
	    mode (Optional[str]): Selected retrieval operation.
	    query (Optional[str]): Latest search query.
	    ra (Optional[float]): Right ascension supplied or returned by Sky-Map.
	    dec (Optional[float]): Declination supplied or returned by Sky-Map.
	    zoom (Optional[int]): Requested map zoom level.
	    image_source (Optional[str]): Requested sky imagery source.
	    box_color (Optional[str]): Marker box color.
	    show_box (Optional[bool]): Marker box visibility flag.
	    show_grid (Optional[bool]): Coordinate grid visibility flag.
	    show_lines (Optional[bool]): Constellation line visibility flag.
	    show_boundaries (Optional[bool]): Constellation boundary visibility flag.
	    show_const_names (Optional[bool]): Constellation name visibility flag.
	    width (Optional[int]): Requested static image width in pixels.
	    height (Optional[int]): Requested static image height in pixels.
	    magnitude (Optional[float]): Requested stellar magnitude threshold.
	    agents (Optional[str]): Configured HTTP user-agent.
	    timeout (Optional[int]): Request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	"""
	search_url: Optional[ str ]
	link_url: Optional[ str ]
	image_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	query: Optional[ str ]
	ra: Optional[ float ]
	dec: Optional[ float ]
	zoom: Optional[ int ]
	image_source: Optional[ str ]
	box_color: Optional[ str ]
	show_box: Optional[ bool ]
	show_grid: Optional[ bool ]
	show_lines: Optional[ bool ]
	show_boundaries: Optional[ bool ]
	show_const_names: Optional[ bool ]
	width: Optional[ int ]
	height: Optional[ int ]
	magnitude: Optional[ float ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure XML search, interactive chart and static image endpoints, DSS2 imagery,
		    display defaults, and 900 by 450 static image dimensions.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.search_url = 'https://server1.sky-map.org/search'
		self.link_url = 'https://www.sky-map.org/'
		self.image_url = 'https://server2.sky-map.org/map'
		self.url = None
		self.params = { }
		self.mode = 'object_chart'
		self.query = ''
		self.ra = 0.0
		self.dec = 0.0
		self.zoom = 5
		self.image_source = 'DSS2'
		self.box_color = 'yellow'
		self.show_box = True
		self.show_grid = True
		self.show_lines = True
		self.show_boundaries = True
		self.show_const_names = False
		self.width = 900
		self.height = 450
		self.magnitude = 7.5
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'search_url', 'link_url', 'image_url', 'url', 'params', 'mode', 'query', 'ra',
				'dec', 'zoom', 'image_source', 'box_color', 'show_box', 'show_grid', 'show_lines',
				'show_boundaries', 'show_const_names', 'width', 'height', 'magnitude',
				'search_object', 'fetch_object_chart', 'fetch_coordinate_chart',
				'fetch_static_chart', 'fetch', 'create_schema' ]
	
	def flag( self, value: bool, invert: bool=False ) -> int:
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
		    Error: Raised when validation or flag conversion fails.
		"""
		try:

			throw_if( 'value', value )

			throw_if( 'invert', invert )

			if invert:
				return 0 if value else 1
			
			return 1 if value else 0
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = 'flag( self, value: bool, invert: bool=False ) -> int'
			Logger( ).write( exception )
			raise exception

	def search_object( self, name: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:


			throw_if( 'name', name )

			throw_if( 'time', time )

			self.query = name
			self.timeout = time
			self.url = self.search_url
			self.params = { 'star': self.query }
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			root = ET.fromstring( self.response.text )
			status = root.findtext( 'status', default='' )
			verbiage = root.findtext( 'verbiage', default='' )
			star = root.find( 'star' )
			
			if star is None:
				return { 'mode': 'object_search', 'url': self.url, 'params': self.params,
						'status': status, 'verbiage': verbiage, 'data': { } }
			
			result = { 'id': star.attrib.get( 'id', '' ),
					'catalog_id': star.findtext( 'catId', default='' ),
					'constellation': star.findtext( 'constellation', default='' ),
					'ra': float( star.findtext( 'ra', default='0' ) ),
					'dec': float( star.findtext( 'de', default='0' ) ),
					'magnitude': star.findtext( 'mag', default='' ) }
			
			self.ra = result[ 'ra' ]
			self.dec = result[ 'dec' ]
			
			return { 'mode': 'object_search', 'url': self.url, 'params': self.params,
					'status': status, 'verbiage': verbiage, 'data': result }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = 'search_object( self, name: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_object_chart( self, name: str, zoom: int=5, box_color: str='yellow',
			show_box: bool=True, image_source: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Construct an interactive object chart and search for the object.

		Purpose:
		    Prepare the chart URL without fetching the chart page, then execute the XML object
		    search. The search updates instance URL and parameters before packaging the result.

		Args:
		    name (str): Nonblank astronomical object name.
		    zoom (int): Map zoom level. Defaults to 5.
		    box_color (str): Marker box color. Defaults to 'yellow'.
		    show_box (bool): Display the marker box. Defaults to True.
		    image_source (str): Optional imagery source identifier; omitted from the query when
		        blank. Defaults to an empty string.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, latest search URL and parameters, prepared chart URL, and object
		        search result.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'show_box', show_box )

			throw_if( 'name', name )
			self.mode = 'object_chart'
			self.query = name
			self.zoom = zoom
			self.box_color = box_color
			self.show_box = show_box
			self.image_source = image_source
			
			self.url = self.link_url
			self.params = { 'object': self.query, 'zoom': self.zoom,
					'show_box': self.flag( self.show_box ), 'box_color': self.box_color }
			
			if self.image_source:
				self.params[ 'img_source' ] = self.image_source
			
			link = requests.Request( 'GET', self.url, params=self.params ).prepare( ).url
			
			search = self.search_object( name=self.query, time=time ) or { }
			
			return { 'mode': self.mode, 'url': self.url, 'params': self.params, 'chart_url': link,
					'search': search }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = "fetch_object_chart( self, name: str, zoom: int=5, box_color: str='yellow', show_box: bool = True, image_source: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_coordinate_chart( self, ra: float, dec: float, zoom: int=5,
			box_color: str='yellow', show_box: bool=True, show_grid: bool=True,
			show_lines: bool=True, show_boundaries: bool=True,
			image_source: str='' ) -> Dict[ str, Any ] | None:
		"""Construct an interactive coordinate chart URL.

		Purpose:
		    Prepare a coordinate chart URL with marker and overlay settings; grid, line and boundary
		    flags use inverted numeric encoding. No HTTP request is issued.

		Args:
		    ra (float): Right ascension value passed to Sky-Map.
		    dec (float): Declination value passed to Sky-Map.
		    zoom (int): Map zoom level. Defaults to 5.
		    box_color (str): Marker box color. Defaults to 'yellow'.
		    show_box (bool): Display the marker box. Defaults to True.
		    show_grid (bool): Display the coordinate grid. Defaults to True.
		    show_lines (bool): Display constellation lines. Defaults to True.
		    show_boundaries (bool): Display constellation boundaries. Defaults to True.
		    image_source (str): Optional imagery source identifier; omitted from the query when
		        blank. Defaults to an empty string.

		Returns:
		    Dict[str, Any]: Mode, base URL, chart parameters, and prepared interactive chart URL.

		Raises:
		    Error: Raised when validation or URL construction fails.
		"""
		try:
			throw_if( 'show_box', show_box )

			throw_if( 'show_grid', show_grid )

			throw_if( 'show_lines', show_lines )

			throw_if( 'show_boundaries', show_boundaries )

			self.mode = 'coordinate_chart'
			self.ra = ra
			self.dec = dec
			self.zoom = zoom
			self.box_color = box_color
			self.show_box = show_box
			self.show_grid = show_grid
			self.show_lines = show_lines
			self.show_boundaries = show_boundaries
			self.image_source = image_source
			
			self.url = self.link_url
			self.params = { 'ra': self.ra, 'de': self.dec, 'zoom': self.zoom,
					'show_box': self.flag( self.show_box ), 'box_color': self.box_color,
					'show_grid': self.flag( self.show_grid, invert=True ),
					'show_constellation_lines': self.flag( self.show_lines, invert=True ),
					'show_constellation_boundaries': self.flag( self.show_boundaries, invert=True
					) }
			
			if self.image_source:
				self.params[ 'img_source' ] = self.image_source
			
			link = requests.Request( 'GET', self.url, params=self.params ).prepare( ).url
			
			return { 'mode': self.mode, 'url': self.url, 'params': self.params, 'chart_url': link }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = "fetch_coordinate_chart( self, ra: float, dec: float, zoom: int=5, box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, image_source: str='' ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_static_chart( self, ra: float, dec: float, zoom: int=5,
			image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True,
			show_boundaries: bool=True, show_const_names: bool=False, width: int=900,
			height: int=450, magnitude: float = 7.5 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation or URL construction fails.
		"""
		try:
			throw_if( 'show_grid', show_grid )

			throw_if( 'show_lines', show_lines )

			throw_if( 'show_boundaries', show_boundaries )

			throw_if( 'show_const_names', show_const_names )

			self.mode = 'static_chart'
			self.ra = ra
			self.dec = dec
			self.zoom = zoom
			self.image_source = image_source
			self.show_grid = show_grid
			self.show_lines = show_lines
			self.show_boundaries = show_boundaries
			self.show_const_names = show_const_names
			self.width = width
			self.height = height
			self.magnitude = magnitude
			
			self.url = self.image_url
			self.params = { 'type': 'FULL', 'w': self.width, 'h': self.height, 'ra': self.ra,
					'de': self.dec, 'zoom': self.zoom, 'mag': self.magnitude,
					'show_grid': self.flag( self.show_grid ), 'grid_color': '404040',
					'grid_color_zero': '808080',
					'show_constellation_lines': self.flag( self.show_lines ),
					'show_constellation_boundaries': self.flag( self.show_boundaries ),
					'show_const_names': self.flag( self.show_const_names ),
					'img_source': self.image_source }
			
			image_link = requests.Request( 'GET', self.url, params=self.params ).prepare( ).url
			
			return { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'image_url': image_link }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = "fetch_static_chart( self, ra: float, dec: float, zoom: int=5, image_source: str = 'DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, width: int=900, height: int=450, magnitude: float = 7.5 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='object_chart', query: str='', ra: float=0.0,
			dec: float=0.0, zoom: int=5, image_source: str='DSS2', box_color: str='yellow',
			show_box: bool = True, show_grid: bool=True, show_lines: bool=True,
			show_boundaries: bool=True, show_const_names: bool=False, width: int=900,
			height: int=450, magnitude: float = 7.5,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a Sky-Map chart operation.

		Purpose:
		    Normalize mode and select XML object search, object chart, coordinate chart, or static
		    chart. The default DSS2 source is omitted from interactive chart requests.

		Args:
		    mode (str): object_search, object_chart, coordinate_chart, or static_chart. Defaults to
		        'object_chart'; blank selects the same mode.
		    query (str): Object name for object modes. Defaults to an empty string.
		    ra (float): Right ascension value passed to Sky-Map. Defaults to 0.0.
		    dec (float): Declination value passed to Sky-Map. Defaults to 0.0.
		    zoom (int): Map zoom level. Defaults to 5.
		    image_source (str): Sky imagery source identifier. Defaults to 'DSS2'.
		    box_color (str): Marker box color. Defaults to 'yellow'.
		    show_box (bool): Display the marker box. Defaults to True.
		    show_grid (bool): Display the coordinate grid. Defaults to True.
		    show_lines (bool): Display constellation lines. Defaults to True.
		    show_boundaries (bool): Display constellation boundaries. Defaults to True.
		    show_const_names (bool): Display constellation names. Defaults to False.
		    width (int): Requested static image width in pixels. Defaults to 900.
		    height (int): Requested static image height in pixels. Defaults to 450.
		    magnitude (float): Requested stellar magnitude threshold. Defaults to 7.5.
		    time (int): HTTP timeout for object search or object chart mode. Defaults to 20.

		Returns:
		    Dict[str, Any]: Search metadata or prepared chart URL and parameters for the selected
		        mode.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			active_mode = (mode or 'object_chart').strip( ).lower( )
			if active_mode == 'object_search':
				return self.search_object( name=query, time=time )
			if active_mode == 'object_chart':
				return self.fetch_object_chart( name=query, zoom=zoom, box_color=box_color,
					show_box=show_box, image_source=image_source if image_source != 'DSS2' else
					'', time=time )
			if active_mode == 'coordinate_chart':
				return self.fetch_coordinate_chart( ra=ra, dec=dec, zoom=zoom,
					box_color=box_color, show_box=show_box, show_grid=show_grid,
					show_lines=show_lines, show_boundaries=show_boundaries,
					image_source=image_source if image_source != 'DSS2' else '' )
			
			if active_mode == 'static_chart':
				return self.fetch_static_chart( ra=ra, dec=dec, zoom=zoom,
					image_source=image_source, show_grid=show_grid, show_lines=show_lines,
					show_boundaries=show_boundaries, show_const_names=show_const_names,
					width=width, height=height, magnitude=magnitude )
			
			raise ValueError( "Unsupported mode. Use 'object_search', 'object_chart', "
			                  "'coordinate_chart', or 'static_chart'." )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = "fetch( self, mode: str='object_chart', query: str='', ra: float=0.0, dec: float = 0.0, zoom: int=5, image_source: str='DSS2', box_color: str='yellow', show_box: bool = True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, width: int=900, height: int=450, magnitude: float = 7.5, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible function description with object parameter definitions and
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
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': f'{description.strip( )} This function uses the {tool.strip( )} '
					               f'service.',
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'StarChart'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
