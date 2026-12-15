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
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from sscws.sscws import SscWs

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

class SatelliteCenter( Fetcher ):
	"""NASA Satellite Situation Center retrieval adapter.

	Purpose:
	    Retrieve observatory and ground-station inventories through SscWs and spacecraft location
	    data through the SSC REST service, retaining the returned dictionaries and checking
	    reported provider status.

	Attributes:
	    ssc (Optional[SscWs]): SscWs client used for inventory retrieval.
	    url (Optional[str]): Base SSC REST service URL.
	    params (Optional[Dict[str, Any]]): Latest spacecraft-location query parameters.
	    observatories (Optional[List[Dict[str, Any]]]): Observatory records extracted from the
	        latest observatory response.
	    ground_stations (Optional[List[Dict[str, Any]]]): Ground-station records extracted from the
	        latest station response.
	    timeout (Optional[int]): Current request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    agents (Optional[str]): Configured HTTP user-agent.
	    observatory_ids (str): Comma-separated SSC spacecraft identifiers.
	    start_time (str): Beginning UTC timestamp for location retrieval.
	    end_time (str): Ending UTC timestamp for location retrieval.
	    coordinate_systems (str): Comma-separated SSC coordinate system identifiers.
	    resolution_factor (int): Requested sampling resolution factor.
	    request_url (str): Complete spacecraft-location endpoint URL.
	    response (Optional[Response]): Latest direct HTTP response from location retrieval.
	    result (Optional[Dict[str, Any]]): Latest SSC inventory or spacecraft-location response
	        dictionary.
	"""
	ssc: Optional[ SscWs ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	observatories: Optional[ List[ Dict[ str, Any ] ] ]
	ground_stations: Optional[ List[ Dict[ str, Any ] ] ]
	timeout: Optional[ int ]
	observatory_ids: str
	start_time: str
	end_time: str
	coordinate_systems: str
	resolution_factor: int
	request_url: str
	
	def __init__( self ) -> None:
		"""Initialize SSC retrieval configuration.

		Purpose:
		    Configure the SSC REST endpoint, JSON headers, twenty-second timeout, default GSE
		    coordinate system, resolution factor of one, and empty inventory state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.ssc = None
		self.url = 'https://sscweb.gsfc.nasa.gov/WS/sscr/2'
		self.params = { }
		self.observatories = [ ]
		self.ground_stations = [ ]
		self.timeout = 20
		self.observatory_ids = ''
		self.start_time = ''
		self.end_time = ''
		self.coordinate_systems = 'gse'
		self.resolution_factor = 1
		self.request_url = ''
		self.headers = { }
		self.agents = cfg.AGENTS
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'url', 'timeout', 'headers', 'fetch_observatories', 'fetch_ground_stations',
				'fetch_locations', 'fetch', ]
	
	def fetch_observatories( self ) -> Dict[ str, Any ] | None:
		"""Retrieve the spacecraft observatory inventory.

		Purpose:
		    Construct SscWs with the current user-agent and timeout, request observatory metadata,
		    check the returned dictionary and status, and retain its Observatory records.

		Returns:
		    Dict[str, Any]: Complete SSC observatory response dictionary.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			self.ssc = SscWs( user_agent=self.agents, timeout=self.timeout )
			self.result = self.ssc.get_observatories( )
			if not isinstance( self.result, dict ):
				raise ValueError( 'SSC observatories response must be a dictionary.' )
			if self.result.get( 'HttpStatus', 200 ) != 200:
				raise ValueError( self.result.get( 'ErrorMessage',
					self.result.get( 'HttpText', 'SSC observatories request failed.' ) ) )
			self.observatories = self.result.get( 'Observatory', [ ] )
			return self.result
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'SatelliteCenter'
			exception.method = 'fetch_observatories( self ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_ground_stations( self ) -> Dict[ str, Any ] | None:
		"""Retrieve the ground-station inventory.

		Purpose:
		    Construct SscWs with the current user-agent and timeout, request ground-station metadata,
		    check the returned dictionary and status, and retain its GroundStation records.

		Returns:
		    Dict[str, Any]: Complete SSC ground-station response dictionary.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			self.ssc = SscWs( user_agent=self.agents, timeout=self.timeout )
			self.result = self.ssc.get_ground_stations( )
			if not isinstance( self.result, dict ):
				raise ValueError( 'SSC ground stations response must be a dictionary.' )
			if self.result.get( 'HttpStatus', 200 ) != 200:
				raise ValueError( self.result.get( 'ErrorMessage',
					self.result.get( 'HttpText', 'SSC ground stations request failed.' ) ) )
			self.ground_stations = self.result.get( 'GroundStation', [ ] )
			return self.result
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'SatelliteCenter'
			exception.method = 'fetch_ground_stations( self ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_locations( self, observatories: str, start_time: str,
			end_time: str, coordinate_systems: str='gse',
			resolution_factor: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve spacecraft location data.

		Purpose:
		    Validate SSC identifiers, coordinate systems, UTC interval, and resolution factor;
		    construct the REST endpoint and return its decoded response after checking HTTP and
		    provider status.

		Args:
		    observatories (str): Nonblank comma-separated SSC identifiers containing letters, digits,
		        underscores, or hyphens.
		    start_time (str): Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before
		        end_time.
		    end_time (str): Ending UTC timestamp in YYYYMMDDTHHMMSSZ format.
		    coordinate_systems (str): Comma-separated coordinate systems: geo, gm, gse, gsm, sm,
		        geitod, or geij2000. Defaults to 'gse'.
		    resolution_factor (int): Sampling resolution factor of at least 1. Defaults to 1.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Complete decoded SSC spacecraft-location response.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			throw_if( 'observatories', observatories )
			throw_if( 'start_time', start_time )
			throw_if( 'end_time', end_time )
			throw_if( 'coordinate_systems', coordinate_systems )
			throw_if( 'resolution_factor', resolution_factor )
			throw_if( 'time', time )
			self.observatory_ids = observatories
			self.start_time = start_time
			self.end_time = end_time
			self.coordinate_systems = coordinate_systems
			self.resolution_factor = resolution_factor
			self.timeout = time
			if self.resolution_factor < 1:
				raise ValueError( 'resolution_factor must be greater than or equal to 1.' )
			if not re.fullmatch( r'[A-Za-z0-9_-]+(?:,[A-Za-z0-9_-]+)*',
					self.observatory_ids ):
				raise ValueError( 'observatories must contain comma-separated SSC identifiers.' )

			supported = { 'geo', 'gm', 'gse', 'gsm', 'sm', 'geitod', 'geij2000' }
			requested = self.coordinate_systems.split( ',' )
			if any( item not in supported for item in requested ):
				raise ValueError( 'Unsupported SSC coordinate system.' )

			pattern = r'\d{8}T\d{6}Z'
			if not re.fullmatch( pattern, self.start_time ) or not re.fullmatch(
					pattern, self.end_time ):
				raise ValueError(
					'SSC location times must use YYYYMMDDTHHMMSSZ (UTC).' )
			start_date = dt.datetime.strptime( self.start_time, '%Y%m%dT%H%M%SZ' )
			end_date = dt.datetime.strptime( self.end_time, '%Y%m%dT%H%M%SZ' )
			if start_date >= end_date:
				raise ValueError( 'start_time must precede end_time.' )

			self.request_url = (f'{self.url}/locations/{self.observatory_ids}/'
				f'{self.start_time},{self.end_time}/{self.coordinate_systems}/')
			self.params = { 'resolutionFactor': self.resolution_factor }
			self.response = requests.get( url=self.request_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.result = self.response.json( )
			if not isinstance( self.result, dict ):
				raise ValueError( 'SSC locations response must be a dictionary.' )
			if self.result.get( 'HttpStatus', 200 ) != 200:
				raise ValueError( self.result.get( 'ErrorMessage',
					self.result.get( 'HttpText', 'SSC locations request failed.' ) ) )
			return self.result
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'SatelliteCenter'
			exception.method = "fetch_locations( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='observatories', query: str='', start_time: str='',
			end_time: str = '', coordinate_systems: str='gse',
			resolution_factor: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an SSC retrieval operation.

		Purpose:
		    Normalize the requested mode and delegate to observatory, ground-station, or
		    spacecraft-location retrieval. Inventory modes use the current instance timeout; location
		    mode uses the supplied timeout.

		Args:
		    mode (str): observatories, ground_stations, or locations. Defaults to 'observatories'; a
		        blank mode selects observatories.
		    query (str): Comma-separated SSC observatory identifiers for locations mode. Defaults to
		        an empty string.
		    start_time (str): Beginning UTC timestamp in YYYYMMDDTHHMMSSZ format, strictly before
		        end_time. Defaults to an empty string; required in locations mode.
		    end_time (str): Ending UTC timestamp in YYYYMMDDTHHMMSSZ format. Defaults to an empty
		        string; required in locations mode.
		    coordinate_systems (str): Comma-separated coordinate systems: geo, gm, gse, gsm, sm,
		        geitod, or geij2000. Defaults to 'gse'.
		    resolution_factor (int): Sampling resolution factor of at least 1. Defaults to 1.
		    time (int): Location request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Complete SSC response for the selected operation.

		Raises:
		    Error: Raised when input validation, provider retrieval, or response processing fails.
		"""
		try:
			active_mode = (mode or 'observatories').strip( ).lower( )
			if active_mode == 'observatories':
				return self.fetch_observatories( )
			
			if active_mode == 'ground_stations':
				return self.fetch_ground_stations( )
			
			if active_mode == 'locations':
				return self.fetch_locations( observatories=query, start_time=start_time,
					end_time=end_time, coordinate_systems=coordinate_systems,
					resolution_factor=resolution_factor, time=time )
			
			raise ValueError( "Use 'observatories', 'ground_stations', or 'locations'." )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'SatelliteCenter'
			exception.method = "fetch( self, **args ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
