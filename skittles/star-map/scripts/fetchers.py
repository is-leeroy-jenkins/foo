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

import re
import time
import urllib.parse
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

class StarMap( Fetcher ):
	"""Sky-Map interactive page and snapshot adapter.

	Purpose:
	    Request interactive sky-map pages by object or coordinates and retrieve snapshot pages
	    containing links to available image formats.

	Attributes:
	    base_url (Optional[str]): Interactive Sky-Map page URL.
	    snapshot_url (Optional[str]): Sky-Map snapshot page URL.
	    image_source (Optional[str]): Requested sky imagery source.
	    object (Optional[str]): Latest named object.
	    right_ascension (Optional[float]): Latest right ascension value.
	    declination (Optional[float]): Latest declination value.
	    box_color (Optional[str]): Marker box color.
	    show_box (Optional[bool]): Marker box visibility flag.
	    show_grid (Optional[bool]): Coordinate grid visibility flag.
	    show_lines (Optional[bool]): Constellation line visibility flag.
	    show_boundaries (Optional[bool]): Constellation boundary visibility flag.
	    show_const_names (Optional[bool]): Constellation name visibility flag.
	    zoom (Optional[int]): Requested map zoom level.
	    params (Optional[Dict[str, Any]]): Latest provider request parameters.
	    timeout (Optional[int]): Request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    agents (Optional[str]): Configured HTTP user-agent.
	    response (Optional[Response]): Latest HTTP response.
	"""
	base_url: Optional[ str ]
	snapshot_url: Optional[ str ]
	image_source: Optional[ str ]
	object: Optional[ str ]
	right_ascension: Optional[ float ]
	declination: Optional[ float ]
	box_color: Optional[ str ]
	show_box: Optional[ bool ]
	show_grid: Optional[ bool ]
	show_lines: Optional[ bool ]
	show_boundaries: Optional[ bool ]
	show_const_names: Optional[ bool ]
	zoom: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure interactive and snapshot URLs, DSS2 imagery, yellow marker box, grid and
		    constellation overlays, zoom level five, and a twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://www.sky-map.org/'
		self.snapshot_url = 'https://www.sky-map.org/snapshot'
		self.image_source = 'DSS2'
		self.object = None
		self.right_ascension = None
		self.declination = None
		self.box_color = 'yellow'
		self.show_box = True
		self.show_grid = True
		self.show_lines = True
		self.show_boundaries = True
		self.show_const_names = False
		self.zoom = 5
		self.params = { }
		self.timeout = 20
		self.headers = { }
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[
				'Accept' ] = 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'snapshot_url', 'object', 'right_ascension', 'declination',
				'image_source', 'zoom', 'show_box', 'show_grid', 'show_lines', 'show_boundaries',
				'show_const_names', 'box_color', 'params', 'fetch_object_link',
				'fetch_coordinate_link', 'fetch_snapshot', 'fetch', ]
	
	def normalize( self, value: bool ) -> str:
		"""Encode a display flag.

		Purpose:
		    Convert a truthy value to the string '1' and a falsey value to '0' after checking for a
		    missing argument.

		Args:
		    value (bool): Display flag.

		Returns:
		    str: '1' or '0'.

		Raises:
		    Error: Raised when validation or conversion fails.
		"""
		try:

			throw_if( 'value', value )

			return '1' if value else '0'
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = 'normalize( self, value: bool ) -> str'
			Logger( ).write( exception )
			raise exception

	def extract_links( self, html: str, base_url: str ) -> Dict[ str, str ]:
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
		    Error: Raised when link extraction fails.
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
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = 'extract_links( self, html: str, base_url: str ) -> Dict[ str, str ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_object_link( self, name: str, zoom: int=5, box_color: str='yellow',
			show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'show_box', show_box )

			throw_if( 'name', name )
			
			self.object = name
			self.zoom = zoom
			self.box_color = box_color
			self.show_box = show_box

			throw_if( 'time', time )
			self.timeout = time
			
			self.params = { 'object': self.object, 'show_box': self.normalize( self.show_box ),
					'zoom': str( self.zoom ), 'box_color': self.box_color, 'box_width': '50',
					'box_height': '50', }
			
			interactive_url = f'{self.base_url}?{urllib.parse.urlencode( self.params )}'
			
			self.response = requests.get( url=self.base_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			
			return { 'mode': 'object_link', 'object': self.object, 'zoom': self.zoom,
					'params': self.params, 'interactive_url': interactive_url,
					'status_code': self.response.status_code,
					'html_preview': self.response.text[ : 2000 ], }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = "fetch_object_link( self, name: str, zoom: int=5, box_color: str='yellow', show_box: bool=True, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_coordinate_link( self, ra: float, dec: float, zoom: int=5,
			box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True,
			show_lines: bool=True, show_boundaries: bool=True,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve an interactive coordinate map page.

		Purpose:
		    Construct a coordinate-centered URL with marker, grid, and constellation options, issue
		    a GET request, and return metadata and an HTML preview.

		Args:
		    ra (float): Right ascension value passed to Sky-Map.
		    dec (float): Declination value passed to Sky-Map.
		    zoom (int): Map zoom level. Defaults to 5.
		    box_color (str): Marker box color. Defaults to 'yellow'.
		    show_box (bool): Display the marker box. Defaults to True.
		    show_grid (bool): Display the coordinate grid. Defaults to True.
		    show_lines (bool): Display constellation lines. Defaults to True.
		    show_boundaries (bool): Display constellation boundaries. Defaults to True.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, target, zoom, submitted parameters, interactive URL, HTTP status,
		        and first 2000 characters of HTML.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'show_box', show_box )

			throw_if( 'show_grid', show_grid )

			throw_if( 'show_lines', show_lines )

			throw_if( 'show_boundaries', show_boundaries )

			throw_if( 'ra', ra )
			throw_if( 'dec', dec )
			
			self.right_ascension = ra
			self.declination = dec
			self.zoom = zoom
			self.box_color = box_color
			self.show_box = show_box
			self.show_grid = show_grid
			self.show_lines = show_lines
			self.show_boundaries = show_boundaries

			throw_if( 'time', time )
			self.timeout = time
			
			self.params = { 'ra': f'{self.right_ascension}', 'de': f'{self.declination}',
					'show_box': self.normalize( self.show_box ), 'zoom': str( self.zoom ),
					'box_color': self.box_color, 'show_grid': self.normalize( self.show_grid ),
					'show_constellation_lines': self.normalize( self.show_lines ),
					'show_constellation_boundaries': self.normalize( self.show_boundaries ), }
			
			interactive_url = f'{self.base_url}?{urllib.parse.urlencode( self.params )}'
			
			self.response = requests.get( url=self.base_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			
			return { 'mode': 'coordinate_link', 'ra': self.right_ascension, 'dec':
				self.declination,
					'zoom': self.zoom, 'params': self.params, 'interactive_url': interactive_url,
					'status_code': self.response.status_code,
					'html_preview': self.response.text[ : 2000 ], }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = "fetch_coordinate_link( self, ra: float, dec: float, zoom: int=5, box_color: str = 'yellow', show_box: bool=True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_snapshot( self, ra: float, dec: float, zoom: int=10,
			image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True,
			show_boundaries: bool=True, show_const_names: bool=False,
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'show_grid', show_grid )

			throw_if( 'show_lines', show_lines )

			throw_if( 'show_boundaries', show_boundaries )

			throw_if( 'show_const_names', show_const_names )

			throw_if( 'ra', ra )
			throw_if( 'dec', dec )
			
			self.right_ascension = ra
			self.declination = dec
			self.zoom = zoom
			self.image_source = image_source
			self.show_grid = show_grid
			self.show_lines = show_lines
			self.show_boundaries = show_boundaries
			self.show_const_names = show_const_names

			throw_if( 'time', time )
			self.timeout = time
			
			self.params = { 'ra': f'{self.right_ascension}', 'de': f'{self.declination}',
					'zoom': str( self.zoom ), 'img_source': self.image_source,
					'show_grid': self.normalize( self.show_grid ),
					'show_constellation_lines': self.normalize( self.show_lines ),
					'show_constellation_boundaries': self.normalize( self.show_boundaries ),
					'show_const_names': self.normalize( self.show_const_names ), }
			
			page_url = f'{self.snapshot_url}?{urllib.parse.urlencode( self.params )}'
			
			self.response = requests.get( url=self.snapshot_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			
			image_links = self.extract_links( html=self.response.text, base_url=self.snapshot_url )
			
			return { 'mode': 'snapshot', 'ra': self.right_ascension, 'dec': self.declination,
					'zoom': self.zoom, 'image_source': self.image_source, 'params': self.params,
					'snapshot_page_url': page_url, 'image_links': image_links,
					'preferred_image_url': image_links.get( 'png' ) or image_links.get( 'jpeg',
						'' ),
					'status_code': self.response.status_code,
					'html_preview': self.response.text[ : 2000 ], }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = "fetch_snapshot( self, ra: float, dec: float, zoom: int=10, image_source: str='DSS2', show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='object_link', query: str='', ra: float=0.0,
			dec: float=0.0, zoom: int=5, image_source: str='DSS2', box_color: str='yellow',
			show_box: bool=True, show_grid: bool=True, show_lines: bool=True,
			show_boundaries: bool=True, show_const_names: bool=False,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a Sky-Map retrieval operation.

		Purpose:
		    Select object_link, coordinate_link, or snapshot and forward applicable map options.

		Args:
		    mode (str): object_link, coordinate_link, or snapshot. Defaults to 'object_link'.
		    query (str): Object name for object_link. Defaults to an empty string.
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
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Interactive page or snapshot link metadata for the selected operation.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			active_mode = mode
			
			if active_mode == 'object_link':
				return self.fetch_object_link( name=query, zoom=zoom, box_color=box_color,
					show_box=show_box, time=time )
			
			if active_mode == 'coordinate_link':
				return self.fetch_coordinate_link( ra=ra, dec=dec, zoom=zoom, box_color=box_color,
					show_box=show_box, show_grid=show_grid, show_lines=show_lines,
					show_boundaries=show_boundaries, time=time )
			
			if active_mode == 'snapshot':
				return self.fetch_snapshot( ra=ra, dec=dec, zoom=zoom, image_source=image_source,
					show_grid=show_grid, show_lines=show_lines, show_boundaries=show_boundaries,
					show_const_names=show_const_names, time=time )
			
			raise ValueError( "Unsupported mode. Use 'object_link', 'coordinate_link', "
			                  "or 'snapshot'." )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'StarMap'
			exception.method = "fetch( self, mode: str='object_link', query: str='', ra: float=0.0, dec: float = 0.0, zoom: int=5, image_source: str='DSS2', box_color: str='yellow', show_box: bool = True, show_grid: bool=True, show_lines: bool=True, show_boundaries: bool=True, show_const_names: bool=False, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
