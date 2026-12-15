"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_tide_predictions.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_tide_predictions.py' company='Terry D. Eppler'>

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
    fetch_tide_predictions.py — TidesAndCurrents skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
import re
import time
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

def fetch_tide_predictions( station_id: str, begin_date: str, end_date: str, datum: str='MLLW', units: str='metric', time_zone: str='gmt', interval: str='hilo', time: int=20 ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.data_url = 'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter'
	state.metadata_url = 'https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi'
	state.mode = 'water-level'
	state.station_id = ''
	state.begin_date = ''
	state.end_date = ''
	state.datum = 'MLLW'
	state.units = 'metric'
	state.time_zone = 'gmt'
	state.interval = 'hilo'
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def validate_station_id( station_id: str ) -> str:
		"""Validate a NOAA station identifier.

		Purpose:
		    Trim the identifier and require the permitted characters and length.

		Args:
		    station_id (str): Station identifier containing 3–20 letters, digits, underscores, or
		        hyphens after trimming.

		Returns:
		    str: Trimmed station identifier.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'station_id', station_id )

			value = station_id.strip( )

			if not re.fullmatch( r'[A-Za-z0-9_-]{3,20}', value ):
				raise ValueError( 'station_id must contain 3 to 20 letters, digits, underscores, '
				                  'or hyphens.' )

			return value

		except Exception as e:
			raise

	def validate_date_range( begin_date: str, end_date: str ) -> Tuple[ str, str ]:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_datum( datum: str ) -> str:
		"""Validate the vertical datum.

		Purpose:
		    Trim and uppercase the datum and accept only the listed codes.

		Args:
		    datum (str): MLLW, MHHW, MHW, MTL, MSL, MLW, NAVD, or STND; trimmed and uppercased.

		Returns:
		    str: Normalized accepted datum.

		Raises:
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_units( units: str ) -> str:
		"""Validate the measurement system.

		Purpose:
		    Trim and lowercase the units and accept metric or english.

		Args:
		    units (str): metric or english; trimmed and lowercased.

		Returns:
		    str: Normalized accepted units.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'units', units )

			value = units.strip( ).lower( )
			allowed = { 'metric', 'english' }

			if value not in allowed:
				raise ValueError( "units must be 'metric' or 'english'." )

			return value

		except Exception as e:
			raise

	def validate_time_zone( time_zone: str ) -> str:
		"""Validate the provider timezone.

		Purpose:
		    Trim and lowercase the timezone and accept the supported codes.

		Args:
		    time_zone (str): gmt, lst, or lst_ldt; trimmed and lowercased.

		Returns:
		    str: Normalized accepted timezone.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'time_zone', time_zone )

			value = time_zone.strip( ).lower( )
			allowed = { 'gmt', 'lst', 'lst_ldt' }

			if value not in allowed:
				raise ValueError( "time_zone must be 'gmt', 'lst', or 'lst_ldt'." )

			return value

		except Exception as e:
			raise

	def validate_interval( interval: str ) -> str:
		"""Validate the prediction interval.

		Purpose:
		    Trim and lowercase the interval and accept only the supported codes.

		Args:
		    interval (str): hilo, h, 1, 5, 6, 10, 15, 30, or 60; trimmed and lowercased.

		Returns:
		    str: Normalized accepted interval.

		Raises:
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def request( url: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )


			state.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
			state.params = { }


			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'NOAA returned an invalid JSON response.' )
			if state.payload.get( 'error' ) or state.payload.get( 'errors' ):
				raise ValueError( 'NOAA returned a provider error.' )
			if state.url == state.data_url:
				key = 'predictions' if state.mode == 'tide-predictions' else 'data'
				if not isinstance( state.payload.get( key ), list ):
					raise ValueError( 'NOAA returned an invalid data collection.' )
			else:
				if not isinstance( state.payload.get( 'stations', state.payload ), (dict, list) ):
					raise ValueError( 'NOAA returned invalid station metadata.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def shape_data_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape observations or predictions.

		Purpose:
		    Read data or, when data is None, predictions; skip non-dictionaries and convert field
		    names to title case with spaces.

		Args:
		    payload (Dict[str, Any]): Decoded provider response object.

		Returns:
		    List[Dict[str, Any]]: Display-oriented observation or prediction rows.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package NOAA station or data records.

		Purpose:
		    Combine mode, station identifier, request metadata, summary, shaped rows, and raw JSON.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, station identifier, URL, request parameters, summary, shaped rows,
		        and raw response.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'station_id': state.station_id, 'url': state.url,
					'params': state.params, 'summary': summarize_rows( rows ), 'rows': rows,
					'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped NOAA records.

		Purpose:
		    Count rows and extract first-row station, value and time with truthiness-based
		    alternative-field selection.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_station, first_value, and first_time.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_station = ''
			first_value = ''
			first_time = ''

			if rows:
				first_station = str( rows[ 0 ].get( 'Name', '' ) or rows[
					0 ].get( 'Station Id', '' ) or state.station_id or '' )
				first_value = str( rows[ 0 ].get( 'V', '' ) or rows[ 0 ].get( 'Value', '' ) or
				                   rows[
					0 ].get( 'Prediction', '' ) or rows[ 0 ].get( 'Predicted Wl', '' ) or '' )
				first_time = str( rows[ 0 ].get( 'T', '' ) or rows[ 0 ].get( 'Time', '' ) or rows[
					0 ].get( 'Date Time', '' ) or '' )

			return { 'count': count, 'first_station': first_station, 'first_value': first_value,
					'first_time': first_time }

		except Exception as e:
			raise

	try:
		throw_if( 'station_id', station_id )
		throw_if( 'begin_date', begin_date )
		throw_if( 'end_date', end_date )


		state.mode = 'tide-predictions'
		state.station_id = validate_station_id( station_id )
		state.begin_date, state.end_date = validate_date_range( begin_date, end_date )
		state.datum = validate_datum( datum )
		state.units = validate_units( units )
		state.time_zone = validate_time_zone( time_zone )
		state.interval = validate_interval( interval )
		throw_if( 'time', time )
		state.timeout = time

		request( url=state.data_url, params={ 'product': 'predictions',
				'application': 'Foo', 'station': state.station_id, 'begin_date':
					state.begin_date,
				'end_date': state.end_date, 'datum': state.datum, 'units': state.units,
				'time_zone': state.time_zone, 'interval': state.interval,
				'format': 'json' }, time=state.timeout )

		rows = shape_data_rows( state.payload )

		return package_response( rows )

	except Exception as e:
		raise
