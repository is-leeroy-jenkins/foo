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

import csv
import datetime as dt
import io
import math
import time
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

class Firms( Fetcher ):
	"""NASA FIRMS fire detection and data-availability adapter.

	Purpose:
	    Retrieve CSV area detections and sensor data-availability records through NASA FIRMS,
	    validate source and geographic filters, shape records, and redact the map-key path
	    segment in returned URLs.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    map_key (Optional[str]): FIRMS map key loaded from configuration.
	    mode (Optional[str]): Selected retrieval operation.
	    source (Optional[str]): Selected fire-detection product source.
	    area_coordinates (Optional[str]): Normalized world selector or west,south,east,north
	        bounds.
	    day_range (Optional[int]): Requested number of days.
	    date (Optional[str]): Optional requested calendar date string.
	    sensor (Optional[str]): Selected data-availability sensor.
	    params (Optional[Dict[str, Any]]): Descriptive request metadata; filters are encoded in
	        the URL.
	    payload (Optional[Any]): Latest raw CSV response text.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL, including the map key before output redaction.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	map_key: Optional[ str ]
	mode: Optional[ str ]
	source: Optional[ str ]
	area_coordinates: Optional[ str ]
	day_range: Optional[ int ]
	date: Optional[ str ]
	sensor: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured FIRMS map key, configure the API base URL and CSV headers,
		    initialize area mode, VIIRS_SNPP_NRT, worldwide bounds, one-day range, ALL sensor
		    selection, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://firms.modaps.eosdis.nasa.gov/api'
		self.map_key = cfg.FIRMS_MAP_KEY
		self.mode = 'area'
		self.source = 'VIIRS_SNPP_NRT'
		self.area_coordinates = 'world'
		self.day_range = 1
		self.date = ''
		self.sensor = 'ALL'
		self.params = { }
		self.payload = ''
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'text/csv', 'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'map_key', 'mode', 'source', 'area_coordinates', 'day_range', 'date',
				'sensor', 'params', 'payload', 'result', 'response', 'url', 'timeout', 'agents',
				'headers', 'validate_mode', 'validate_source',
				'validate_sensor', 'validate_day_range', 'validate_date',
				'validate_area_coordinates', 'csv_to_rows', 'summarize_rows', 'package_response',
				'request_csv', 'fetch_area', 'fetch_data_availability', 'fetch', 'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate the FIRMS retrieval mode.

		Purpose:
		    Trim and lowercase the supplied mode and accept only area or data-availability.

		Args:
		    mode (str): area or data-availability; trimmed and lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			value = mode.strip( ).lower( )
			allowed = { 'area', 'data-availability' }
			if value not in allowed:
				raise ValueError( "Unsupported FIRMS mode. Use 'area' or 'data-availability'." )
			
			return value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_source( self, source: str ) -> str:
		"""Validate a FIRMS product source.

		Purpose:
		    Trim and uppercase the supplied source and accept only the supported LANDSAT, MODIS and
		    VIIRS identifiers.

		Args:
		    source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
		        VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.

		Returns:
		    str: Normalized accepted source.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'source', source )
			value = source.strip( ).upper( )
			allowed = { 'LANDSAT_NRT', 'MODIS_NRT', 'MODIS_SP', 'VIIRS_NOAA20_NRT',
					'VIIRS_NOAA20_SP', 'VIIRS_NOAA21_NRT', 'VIIRS_SNPP_NRT', 'VIIRS_SNPP_SP' }
			
			if value not in allowed:
				raise ValueError( 'Unsupported FIRMS source. Use one of the app-supported '
				                  'LANDSAT, MODIS, or VIIRS source identifiers.' )
			
			return value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'validate_source( self, source: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_sensor( self, sensor: str ) -> str:
		"""Validate a FIRMS sensor selector.

		Purpose:
		    Trim and uppercase the supplied sensor and accept only supported sensor identifiers.

		Args:
		    sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
		        and uppercased.

		Returns:
		    str: Normalized accepted sensor.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'sensor', sensor )
			value = sensor.strip( ).upper( )
			allowed = { 'ALL', 'LANDSAT', 'MODIS', 'VIIRS_SNPP', 'VIIRS_NOAA20', 'VIIRS_NOAA21' }
			if value not in allowed:
				raise ValueError( 'Unsupported FIRMS sensor. Use ALL, LANDSAT, MODIS, '
				                  'VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21.' )
			
			return value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'validate_sensor( self, sensor: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_day_range( self, day_range: int ) -> int:
		"""Validate the requested day range.

		Purpose:
		    Require an integer from one through five, excluding booleans.

		Args:
		    day_range (int): Integer from 1 through 5; booleans are rejected.

		Returns:
		    int: Original accepted day range.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'day_range', day_range )
			value = day_range
			if type( value ) is not int or value < 1 or value > 5:
				raise ValueError( 'day_range must be between 1 and 5.' )
			
			return value
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'validate_day_range( self, day_range: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_date( self, date: str='' ) -> str:
		"""Validate an optional FIRMS date.

		Purpose:
		    Trim the supplied value, allow an empty string, and parse nonempty values with the
		    YYYY-MM-DD format.

		Args:
		    date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
		        string.

		Returns:
		    str: Trimmed date string or an empty string.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			value = ( date or '' ).strip( )
			if not value:
				return ''
			
			dt.datetime.strptime( value, '%Y-%m-%d' )
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = "validate_date( self, date: str='' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def validate_area_coordinates( self, area_coordinates: str='world' ) -> str:
		"""Validate the FIRMS geographic selector.

		Purpose:
		    Normalize world to lowercase or parse four finite geographic coordinates, require strict
		    west-to-east and south-to-north ordering, and serialize using general numeric format.

		Args:
		    area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
		        bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
		        with strictly increasing axes. Defaults to 'world'.

		Returns:
		    str: World selector or comma-separated numeric bounds.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'area_coordinates', area_coordinates )
			value = area_coordinates.strip( )
			if value.lower( ) == 'world':
				return 'world'
			
			parts = [ part.strip( ) for part in value.split( ',' ) ]
			if len( parts ) != 4:
				raise ValueError( 'area_coordinates must be world or west,south,east,north.' )
			
			west, south, east, north = [ float( part ) for part in parts ]
			if not all( math.isfinite( x ) for x in (west, south, east, north) ):
				raise ValueError( 'area_coordinates must be finite.' )
			
			if west < -180.0 or west > 180.0:
				raise ValueError( 'west longitude must be between -180 and 180.' )
			
			if east < -180.0 or east > 180.0:
				raise ValueError( 'east longitude must be between -180 and 180.' )
			
			if south < -90.0 or south > 90.0:
				raise ValueError( 'south latitude must be between -90 and 90.' )
			
			if north < -90.0 or north > 90.0:
				raise ValueError( 'north latitude must be between -90 and 90.' )
			
			if west >= east:
				raise ValueError( 'west longitude must be less than east longitude.' )
			
			if south >= north:
				raise ValueError( 'south latitude must be less than north latitude.' )
			
			return f'{west:g},{south:g},{east:g},{north:g}'
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = "validate_area_coordinates( self, **args ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def csv_to_rows( self, csv_text: str ) -> List[ Dict[ str, Any ] ]:
		"""Parse FIRMS CSV records.

		Purpose:
		    Return no rows for blank text; require at least two nonblank header fields and reject
		    records containing extra cells. Convert field names to title case with spaces, retaining
		    CSV string values and None for missing cells.

		Args:
		    csv_text (str): Raw CSV response text.

		Returns:
		    List[Dict[str, Any]]: Display-oriented CSV record dictionaries.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			text = csv_text or ''
			
			if not text.strip( ):
				return [ ]
			
			reader = csv.DictReader( io.StringIO( text ) )
			if not reader.fieldnames or len( reader.fieldnames ) < 2 or any( not name or not name.strip( ) for name in reader.fieldnames ):
				raise ValueError( 'FIRMS response is not valid CSV data.' )
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for record in reader:
				if not isinstance( record, dict ) or None in record:
					raise ValueError( 'FIRMS response contains malformed rows.' )
				
				row: Dict[ str, Any ] = { }
				
				for key, value in record.items( ):
					friendly_key = str( key ).replace( '_', ' ' ).title( )
					row[ friendly_key ] = value
				
				rows.append( row )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'csv_to_rows( self, csv_text: str ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped FIRMS records.

		Purpose:
		    Count rows and extract date, sensor, latitude and longitude from the first row using
		    alternative display field names and truthiness-based fallbacks.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_date, first_sensor, first_lat, and first_lon.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_date = ''
			first_sensor = ''
			first_lat = ''
			first_lon = ''
			
			if rows:
				first_date = str(
					rows[ 0 ].get( 'Acq Date', '' ) or rows[ 0 ].get( 'Date', '' ) or rows[
						0 ].get( 'Start Date', '' ) or '' )
				first_sensor = str(
					rows[ 0 ].get( 'Sensor', '' ) or rows[ 0 ].get( 'Satellite', '' ) or rows[
						0 ].get( 'Source', '' ) or '' )
				first_lat = str( rows[ 0 ].get( 'Latitude', '' ) or '' )
				first_lon = str( rows[ 0 ].get( 'Longitude', '' ) or '' )
			
			return { 'count': count, 'first_date': first_date, 'first_sensor': first_sensor,
					'first_lat': first_lat, 'first_lon': first_lon }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped FIRMS records.

		Purpose:
		    Combine mode, redacted request URL, descriptive parameters, summary, rows and raw CSV
		    text.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
		        summary, shaped rows, and raw CSV text.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url.replace( f'/{self.map_key}/', '/[REDACTED]/' ), 'params': self.params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request_csv( self, url: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a FIRMS CSV request.

		Purpose:
		    Trim the URL, validate a positive integer timeout, issue a GET, check HTTP status, and
		    retain response text without parsing it. Redact the configured map-key path segment in
		    the returned URL.

		Args:
		    url (str): Nonblank FIRMS request URL.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Redacted URL, retained descriptive parameters, and raw response text.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )

			self.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			
			self.response = requests.get( url=self.url, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.text or ''
			self.result = { 'url': self.url.replace( f'/{self.map_key}/', '/[REDACTED]/' ), 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'request_csv( self, url: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_area( self, source: str, area_coordinates: str='world', day_range: int=1,
			date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve FIRMS area fire-detection records.

		Purpose:
		    Validate source, geographic selector, integer day range and optional date; construct the
		    authenticated area CSV path, retrieve and parse records, and package the response.

		Args:
		    source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
		        VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased.
		    area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
		        bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
		        with strictly increasing axes. Defaults to 'world'.
		    day_range (int): Integer from 1 through 5; booleans are rejected. Defaults to 1.
		    date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
		        string.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
		        summary, shaped rows, and raw CSV text.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'area'
			throw_if( 'source', source )
			self.source = source
			self.source = self.validate_source( self.source )
			self.area_coordinates = self.validate_area_coordinates( area_coordinates )
			self.day_range = self.validate_day_range( day_range )
			self.date = self.validate_date( date )

			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'source': self.source, 'area_coordinates': self.area_coordinates,
					'day_range': self.day_range, 'date': self.date }
			self.url = (f'{self.base_url}/area/csv/{self.map_key}/'
			            f'{self.source}/{self.area_coordinates}/{self.day_range}')
			
			if self.date:
				self.url = f'{self.url}/{self.date}'
			
			self.request_csv( url=self.url, time=self.timeout )
			
			rows = self.csv_to_rows( self.payload )
			
			return self.package_response( rows )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = "fetch_area( self, source: str, area_coordinates: str='world', day_range: int=1, date: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_data_availability( self, sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve FIRMS sensor data availability.

		Purpose:
		    Validate sensor, construct the authenticated data_availability CSV path, retrieve and
		    parse records, and package the result.

		Args:
		    sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
		        and uppercased. Defaults to 'ALL'.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
		        summary, shaped rows, and raw CSV text.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'data-availability'
			self.sensor = self.validate_sensor( sensor )

			throw_if( 'time', time )
			self.timeout = time
			self.params = { 'sensor': self.sensor }
			self.url = (f'{self.base_url}/data_availability/csv/'
			            f'{self.map_key}/{self.sensor}')
			
			self.request_csv( url=self.url, time=self.timeout )
			rows = self.csv_to_rows( self.payload )
			return self.package_response( rows )
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = "fetch_data_availability( self, sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='area', source: str='VIIRS_SNPP_NRT', area_coordinates: str='world',
			day_range: int=1, date: str='', sensor: str='ALL',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a FIRMS retrieval operation.

		Purpose:
		    Validate mode and select area detections or sensor data availability, forwarding
		    applicable arguments.

		Args:
		    mode (str): area or data-availability; trimmed and lowercased. Defaults to 'area'.
		    source (str): LANDSAT_NRT, MODIS_NRT, MODIS_SP, VIIRS_NOAA20_NRT, VIIRS_NOAA20_SP,
		        VIIRS_NOAA21_NRT, VIIRS_SNPP_NRT, or VIIRS_SNPP_SP; trimmed and uppercased. Defaults
		        to 'VIIRS_SNPP_NRT'.
		    area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
		        bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
		        with strictly increasing axes. Defaults to 'world'.
		    day_range (int): Integer from 1 through 5; booleans are rejected. Defaults to 1.
		    date (str): Optional date parsed with YYYY-MM-DD after trimming. Defaults to an empty
		        string.
		    sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
		        and uppercased. Defaults to 'ALL'.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, URL with map-key path segment redacted, descriptive parameters,
		        summary, shaped rows, and raw CSV text.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = self.validate_mode( mode )
			if self.mode == 'area':
				return self.fetch_area( source=source, area_coordinates=area_coordinates,
					day_range=day_range, date=date, time=time )
			
			if self.mode == 'data-availability':
				return self.fetch_data_availability( sensor=sensor, time=time )
			
			raise ValueError( "Unsupported FIRMS mode. Use 'area' or 'data-availability'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = "fetch( self, mode: str='area', source: str='VIIRS_SNPP_NRT', area_coordinates: str = 'world', day_range: int=1, date: str='', sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a function description with object parameter definitions and required argument
		    names.

		Args:
		    function (str): Nonblank function name.
		    tool (str): Nonblank service name.
		    description (str): Nonblank function description.
		    parameters (dict): Parameter-property dictionary.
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
				raise ValueError( 'parameters must be a dict of param_name -> schema definition.' )
			
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': (f'{description.strip( )} This function uses the '
					                f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required, } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Firms'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
