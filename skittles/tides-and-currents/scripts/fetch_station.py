"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_station.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_station.py' company='Terry D. Eppler'>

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
    fetch_station.py — TidesAndCurrents skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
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

def fetch_station( station_id: str, time: int=20 ) -> Dict[ str, Any ] | None:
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

	def shape_station_rows( payload: Dict[ str, Any ] ) -> List[ Dict[ str, Any ] ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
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


		state.mode = 'station'
		state.station_id = validate_station_id( station_id )
		throw_if( 'time', time )
		state.timeout = time

		request( url=f'{state.metadata_url}/stations/{state.station_id}.json', params={ },
			time=state.timeout )

		rows = shape_station_rows( state.payload )

		return package_response( rows )

	except Exception as e:
		raise
