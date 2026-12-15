"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_data_availability.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_data_availability.py' company='Terry D. Eppler'>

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
    fetch_data_availability.py — Firms skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import csv
import io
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

def fetch_data_availability( sensor: str='ALL', time: int=20 ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://firms.modaps.eosdis.nasa.gov/api'
	state.map_key = os.getenv( 'FIRMS_MAP_KEY' )
	state.mode = 'area'
	state.source = 'VIIRS_SNPP_NRT'
	state.area_coordinates = 'world'
	state.day_range = 1
	state.date = ''
	state.sensor = 'ALL'
	state.params = { }
	state.payload = ''
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'text/csv', 'User-Agent': state.agents }

	def validate_sensor( sensor: str ) -> str:
		"""Validate a FIRMS sensor selector.

		Purpose:
		    Trim and uppercase the supplied sensor and accept only supported sensor identifiers.

		Args:
		    sensor (str): ALL, LANDSAT, MODIS, VIIRS_SNPP, VIIRS_NOAA20, or VIIRS_NOAA21; trimmed
		        and uppercased.

		Returns:
		    str: Normalized accepted sensor.

		Raises:
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def request_csv( url: str, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'url', url )

			state.url = url.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time

			state.response = requests.get( url=state.url, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.text or ''
			state.result = { 'url': state.url.replace( f'/{state.map_key}/', '/[REDACTED]/' ), 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def csv_to_rows( csv_text: str ) -> List[ Dict[ str, Any ] ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url.replace( f'/{state.map_key}/', '/[REDACTED]/' ), 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped FIRMS records.

		Purpose:
		    Count rows and extract date, sensor, latitude and longitude from the first row using
		    alternative display field names and truthiness-based fallbacks.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_date, first_sensor, first_lat, and first_lon.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	try:
		state.mode = 'data-availability'
		state.sensor = validate_sensor( sensor )

		throw_if( 'time', time )
		state.timeout = time
		state.params = { 'sensor': state.sensor }
		state.url = (f'{state.base_url}/data_availability/csv/'
		            f'{state.map_key}/{state.sensor}')

		request_csv( url=state.url, time=state.timeout )
		rows = csv_to_rows( state.payload )
		return package_response( rows )
	except Exception as e:
		raise
