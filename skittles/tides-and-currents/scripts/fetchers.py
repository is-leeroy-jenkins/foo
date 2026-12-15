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

class TidesAndCurrents( Fetcher ):
	"""NOAA CO-OPS Tides and Currents retrieval adapter.

	Purpose:
	    Retrieve station metadata, water-level observations, or tide predictions using NOAA
	    metadata and data endpoints, validated station and date arguments, and selectable datum,
	    units and time zone.

	Attributes:
	    data_url (Optional[str]): NOAA CO-OPS data getter endpoint.
	    metadata_url (Optional[str]): NOAA CO-OPS station metadata base URL.
	    mode (Optional[str]): Selected retrieval operation.
	    station_id (Optional[str]): Selected normalized station identifier.
	    begin_date (Optional[str]): Validated beginning calendar date string.
	    end_date (Optional[str]): Validated ending calendar date string.
	    datum (Optional[str]): Selected normalized vertical datum.
	    units (Optional[str]): Selected measurement system.
	    time_zone (Optional[str]): Selected provider timezone setting.
	    interval (Optional[str]): Selected tide-prediction sampling interval.
	    params (Optional[Dict[str, Any]]): Latest request parameters or descriptive request
	        metadata.
	    payload (Optional[Any]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	data_url: Optional[ str ]
	metadata_url: Optional[ str ]
	mode: Optional[ str ]
	station_id: Optional[ str ]
	begin_date: Optional[ str ]
	end_date: Optional[ str ]
	datum: Optional[ str ]
	units: Optional[ str ]
	time_zone: Optional[ str ]
	interval: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure NOAA metadata and data endpoints, water-level mode, MLLW datum, metric units,
		    GMT timezone, hilo prediction interval, JSON headers, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.data_url = 'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter'
		self.metadata_url = 'https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi'
		self.mode = 'water-level'
		self.station_id = ''
		self.begin_date = ''
		self.end_date = ''
		self.datum = 'MLLW'
		self.units = 'metric'
		self.time_zone = 'gmt'
		self.interval = 'hilo'
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'data_url', 'metadata_url', 'mode', 'station_id', 'begin_date', 'end_date',
				'datum', 'units', 'time_zone', 'interval', 'params', 'payload', 'result',
				'response', 'url', 'timeout', 'agents', 'headers', 'validate_mode',
				'validate_station_id', 'validate_date_range', 'validate_datum', 'validate_units',
				'validate_time_zone', 'validate_interval', 'shape_station_rows', 'shape_data_rows',
				'summarize_rows', 'package_response', 'request', 'fetch_station',
				'fetch_water_level', 'fetch_tide_predictions', 'fetch', 'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate the retrieval mode.

		Purpose:
		    Trim and lowercase the mode and reject unsupported operations.

		Args:
		    mode (str): station, water-level, or tide-predictions; trimmed and lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			
			value = mode.strip( ).lower( )
			allowed = { 'station', 'water-level', 'tide-predictions' }
			
			if value not in allowed:
				raise ValueError( "Unsupported NOAA Tides & Currents mode. Use 'station', "
				                  "'water-level', or 'tide-predictions'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_station_id( self, station_id: str ) -> str:
		"""Validate a NOAA station identifier.

		Purpose:
		    Trim the identifier and require the permitted characters and length.

		Args:
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming.

		Returns:
		    str: Trimmed station identifier.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'station_id', station_id )
			
			value = station_id.strip( )
			
			if not re.fullmatch( r'[A-Za-z0-9_-]{3,20}', value ):
				raise ValueError( 'station_id must contain 3 to 20 letters, digits, underscores, '
				                  'or hyphens.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_station_id( self, station_id: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_date_range( self, begin_date: str, end_date: str ) -> Tuple[ str, str ]:
		"""Validate a NOAA calendar date interval.

		Purpose:
		    Require eight digits for each date, parse valid calendar dates, and reject reversed
		    intervals.

		Args:
		    begin_date (str): Valid calendar date in YYYYMMDD format.
		    end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.

		Returns:
		    Tuple[str, str]: Trimmed begin and end date strings.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'begin_date', begin_date )
			throw_if( 'end_date', end_date )
			
			begin_value = begin_date.strip( )
			end_value = end_date.strip( )
			
			if not re.fullmatch( r'\d{8}', begin_value ):
				raise ValueError( 'begin_date must use YYYYMMDD format.' )
			
			if not re.fullmatch( r'\d{8}', end_value ):
				raise ValueError( 'end_date must use YYYYMMDD format.' )
			
			try:
				begin_time = dt.datetime.strptime( begin_value, '%Y%m%d' )
				end_time = dt.datetime.strptime( end_value, '%Y%m%d' )
			except ValueError as exc:
				raise ValueError( 'begin_date and end_date must be valid calendar dates.' ) from exc
			if begin_time > end_time:
				raise ValueError( 'begin_date must be on or before end_date.' )
			
			return begin_value, end_value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_date_range( self, begin_date: str, end_date: str ) -> Tuple[ str, str ]'
			Logger( ).write( exception )
			raise exception
	
	def validate_datum( self, datum: str ) -> str:
		"""Validate the vertical datum.

		Purpose:
		    Trim and uppercase the datum and accept only the listed codes.

		Args:
		    datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.

		Returns:
		    str: Normalized accepted datum.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'datum', datum )
			
			value = datum.strip( ).upper( )
			allowed = { 'MLLW', 'MHHW', 'MHW', 'MTL', 'MSL', 'MLW', 'NAVD', 'STND' }
			
			if value not in allowed:
				raise ValueError( 'datum must be one of MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, '
				                  'or STND.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_datum( self, datum: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_units( self, units: str ) -> str:
		"""Validate the measurement system.

		Purpose:
		    Trim and lowercase the units and accept metric or english.

		Args:
		    units (str): metric or english; trimmed and lowercased.

		Returns:
		    str: Normalized accepted units.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'units', units )
			
			value = units.strip( ).lower( )
			allowed = { 'metric', 'english' }
			
			if value not in allowed:
				raise ValueError( "units must be 'metric' or 'english'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_units( self, units: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_time_zone( self, time_zone: str ) -> str:
		"""Validate the provider timezone.

		Purpose:
		    Trim and lowercase the timezone and accept the supported codes.

		Args:
		    time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased.

		Returns:
		    str: Normalized accepted timezone.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'time_zone', time_zone )
			
			value = time_zone.strip( ).lower( )
			allowed = { 'gmt', 'lst', 'lst_ldt' }
			
			if value not in allowed:
				raise ValueError( "time_zone must be 'gmt', 'lst', or 'lst_ldt'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_time_zone( self, time_zone: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_interval( self, interval: str ) -> str:
		"""Validate the prediction interval.

		Purpose:
		    Trim and lowercase the interval and accept only the supported codes.

		Args:
		    interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased.

		Returns:
		    str: Normalized accepted interval.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'interval', interval )
			
			value = interval.strip( ).lower( )
			allowed = { 'hilo', 'h', '1', '5', '6', '10', '15', '30', '60' }
			
			if value not in allowed:
				raise ValueError( "interval must be one of 'hilo', 'h', '1', '5', '6', '10', "
				                  "'15', '30', or '60'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'validate_interval( self, interval: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def shape_station_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape NOAA station metadata.

		Purpose:
		    Use the first stations list entry, a stations dictionary, or the top-level payload;
		    construct one display-oriented station row even when metadata is empty.

		Args:
		    payload (Dict[str, Any]): Decoded provider response object.

		Returns:
		    List[Dict[str, Any]]: One row containing station ID, name, state, coordinates, timezone,
		        Great Lakes flag, SHEF code, and details link.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			station = payload.get( 'stations', None ) if isinstance( payload, dict ) else None
			
			if isinstance( station, list ):
				station = station[ 0 ] if station else { }
			
			if not isinstance( station, dict ):
				station = payload if isinstance( payload, dict ) else { }
			
			row: Dict[ str, Any ] = { 'Station Id': station.get( 'id', '' ),
					'Name': station.get( 'name', '' ), 'State': station.get( 'state', '' ),
					'Latitude': station.get( 'lat', '' ), 'Longitude': station.get( 'lng', '' ),
					'Time Zone': station.get( 'timezone', '' ),
					'Great Lakes': station.get( 'greatlakes', '' ),
					'Shef Id': station.get( 'shefcode', '' ),
					'Details Link': station.get( 'self', '' ) }
			
			return [ row ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'shape_station_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_data_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape observations or predictions.

		Purpose:
		    Read data or, when data is None, predictions; skip non-dictionaries and convert field
		    names to title case with spaces.

		Args:
		    payload (Dict[str, Any]): Decoded provider response object.

		Returns:
		    List[Dict[str, Any]]: Display-oriented observation or prediction rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			if not isinstance( payload, dict ):
				return rows
			
			records = payload.get( 'data', None )
			
			if records is None:
				records = payload.get( 'predictions', [ ] )
			
			for item in records or [ ]:
				if not isinstance( item, dict ):
					continue
				
				row: Dict[ str, Any ] = { }
				
				for key, value in item.items( ):
					friendly_key = str( key ).replace( '_', ' ' ).title( )
					row[ friendly_key ] = value
				
				rows.append( row )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'shape_data_rows( self, payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped NOAA records.

		Purpose:
		    Count rows and extract first-row station, value and time with truthiness-based
		    alternative-field selection.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_station, first_value, and first_time.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_station = ''
			first_value = ''
			first_time = ''
			
			if rows:
				first_station = str( rows[ 0 ].get( 'Name', '' ) or rows[
					0 ].get( 'Station Id', '' ) or self.station_id or '' )
				first_value = str( rows[ 0 ].get( 'V', '' ) or rows[ 0 ].get( 'Value', '' ) or
				                   rows[
					0 ].get( 'Prediction', '' ) or rows[ 0 ].get( 'Predicted Wl', '' ) or '' )
				first_time = str( rows[ 0 ].get( 'T', '' ) or rows[ 0 ].get( 'Time', '' ) or rows[
					0 ].get( 'Date Time', '' ) or '' )
			
			return { 'count': count, 'first_station': first_station, 'first_value': first_value,
					'first_time': first_time }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package NOAA station or data records.

		Purpose:
		    Combine mode, station identifier, request metadata, summary, shaped rows, and raw JSON.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'station_id': self.station_id, 'url': self.url,
					'params': self.params, 'summary': self.summarize_rows( rows ), 'rows': rows,
					'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, url: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a NOAA request.

		Purpose:
		    Validate URL, timeout and optional dictionary, omit None and blank strings, issue a GET,
		    and validate the JSON object and mode-dependent data collection or station metadata.

		Args:
		    url (str): Nonblank request URL, trimmed before retrieval.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Endpoint URL, request parameters, and raw decoded response.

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
			self.params = { }
			
			
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			for key, value in (params or { }).items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'NOAA returned an invalid JSON response.' )
			if self.payload.get( 'error' ) or self.payload.get( 'errors' ):
				raise ValueError( 'NOAA returned a provider error.' )
			if self.url == self.data_url:
				key = 'predictions' if self.mode == 'tide-predictions' else 'data'
				if not isinstance( self.payload.get( key ), list ):
					raise ValueError( 'NOAA returned an invalid data collection.' )
			else:
				if not isinstance( self.payload.get( 'stations', self.payload ), (dict, list) ):
					raise ValueError( 'NOAA returned invalid station metadata.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'request( self, url: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_station( self, station_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve NOAA station metadata.

		Purpose:
		    Validate station ID, request its metadata JSON endpoint, shape one station row, and
		    package the response.

		Args:
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'station_id', station_id )

			
			self.mode = 'station'
			self.station_id = self.validate_station_id( station_id )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( url=f'{self.metadata_url}/stations/{self.station_id}.json', params={ },
				time=self.timeout )
			
			rows = self.shape_station_rows( self.payload )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = 'fetch_station( self, station_id: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_water_level( self, station_id: str, begin_date: str, end_date: str,
			datum: str='MLLW', units: str='metric', time_zone: str='gmt',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve water-level observations.

		Purpose:
		    Validate station, dates, datum, units and timezone; request the water_level product and
		    shape the returned observation records.

		Args:
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming.
		    begin_date (str): Valid calendar date in YYYYMMDD format.
		    end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
		    datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
		        Defaults to 'MLLW'.
		    units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
		    time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'station_id', station_id )
			throw_if( 'begin_date', begin_date )
			throw_if( 'end_date', end_date )

			
			self.mode = 'water-level'
			self.station_id = self.validate_station_id( station_id )
			self.begin_date, self.end_date = self.validate_date_range( begin_date, end_date )
			self.datum = self.validate_datum( datum )
			self.units = self.validate_units( units )
			self.time_zone = self.validate_time_zone( time_zone )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( url=self.data_url, params={ 'product': 'water_level',
					'application': 'Foo', 'station': self.station_id, 'begin_date':
						self.begin_date,
					'end_date': self.end_date, 'datum': self.datum, 'units': self.units,
					'time_zone': self.time_zone, 'format': 'json' }, time=self.timeout )
			
			rows = self.shape_data_rows( self.payload )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = "fetch_water_level( self, station_id: str, begin_date: str, end_date: str, datum: str = 'MLLW', units: str='metric', time_zone: str='gmt', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_tide_predictions( self, station_id: str, begin_date: str, end_date: str,
			datum: str='MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve tide predictions.

		Purpose:
		    Validate station, dates, datum, units, timezone and interval; request the predictions
		    product and shape the returned records.

		Args:
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming.
		    begin_date (str): Valid calendar date in YYYYMMDD format.
		    end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date.
		    datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
		        Defaults to 'MLLW'.
		    units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
		    time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
		    interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to
		        'hilo'.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'station_id', station_id )
			throw_if( 'begin_date', begin_date )
			throw_if( 'end_date', end_date )

			
			self.mode = 'tide-predictions'
			self.station_id = self.validate_station_id( station_id )
			self.begin_date, self.end_date = self.validate_date_range( begin_date, end_date )
			self.datum = self.validate_datum( datum )
			self.units = self.validate_units( units )
			self.time_zone = self.validate_time_zone( time_zone )
			self.interval = self.validate_interval( interval )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( url=self.data_url, params={ 'product': 'predictions',
					'application': 'Foo', 'station': self.station_id, 'begin_date':
						self.begin_date,
					'end_date': self.end_date, 'datum': self.datum, 'units': self.units,
					'time_zone': self.time_zone, 'interval': self.interval,
					'format': 'json' }, time=self.timeout )
			
			rows = self.shape_data_rows( self.payload )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = "fetch_tide_predictions( self, station_id: str, begin_date: str, end_date: str, datum: str = 'MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo', time: int = 20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='water-level', station_id: str='', begin_date: str='',
			end_date: str='', datum: str='MLLW', units: str='metric', time_zone: str='gmt',
			interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a NOAA CO-OPS retrieval operation.

		Purpose:
		    Validate mode and delegate to station metadata, water-level observations or tide
		    predictions; dates are required for data products and interval applies only to
		    predictions.

		Args:
		    mode (str): station, water-level, or tide-predictions; trimmed and lowercased. Defaults
		        to 'water-level'.
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming. Defaults to an empty string; required in all modes.
		    begin_date (str): Valid calendar date in YYYYMMDD format. Defaults to an empty string;
		        required in data modes.
		    end_date (str): Valid calendar date in YYYYMMDD format, on or after begin_date. Defaults
		        to an empty string; required in data modes.
		    datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.
		        Defaults to 'MLLW'.
		    units (str): metric or english; trimmed and lowercased. Defaults to 'metric'.
		    time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased. Defaults to 'gmt'.
		    interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased. Defaults to
		        'hilo'.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = self.validate_mode( mode )
			
			if self.mode == 'station':
				return self.fetch_station( station_id=station_id, time=time )
			
			if self.mode == 'water-level':
				return self.fetch_water_level( station_id=station_id, begin_date=begin_date,
					end_date=end_date, datum=datum, units=units, time_zone=time_zone, time=time )
			
			if self.mode == 'tide-predictions':
				return self.fetch_tide_predictions( station_id=station_id, begin_date=begin_date,
					end_date=end_date, datum=datum, units=units, time_zone=time_zone,
					interval=interval, time=time )
			
			raise ValueError( "Unsupported mode. Use 'station', 'water-level', or "
			                  "'tide-predictions'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'TidesAndCurrents'
			exception.method = "fetch( self, mode: str='water-level', station_id: str='', begin_date: str='', end_date: str='', datum: str='MLLW', units: str='metric', time_zone: str = 'gmt', interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None"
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
		    parameters (dict): Nonempty parameter-property dictionary.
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
			exception.cause = 'TidesAndCurrents'
			exception.method = 'create_schema( self, **args ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
