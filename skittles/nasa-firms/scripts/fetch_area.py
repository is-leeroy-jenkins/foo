"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_area.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_area.py' company='Terry D. Eppler'>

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
    fetch_area.py — Firms skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import csv
import datetime as dt
import io
import math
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

def fetch_area( source: str, area_coordinates: str='world', day_range: int=1, date: str='', time: int=20 ) -> Dict[ str, Any ] | None:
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

	def validate_source( source: str ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_area_coordinates( area_coordinates: str='world' ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_day_range( day_range: int ) -> int:
		"""Validate the requested day range.

		Purpose:
		    Require an integer from one through five, excluding booleans.

		Args:
		    day_range (int): Integer from 1 through 5; booleans are rejected.

		Returns:
		    int: Original accepted day range.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'day_range', day_range )
			value = day_range
			if type( value ) is not int or value < 1 or value > 5:
				raise ValueError( 'day_range must be between 1 and 5.' )

			return value
		except Exception as e:
			raise

	def validate_date( date: str='' ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			value = ( date or '' ).strip( )
			if not value:
				return ''

			dt.datetime.strptime( value, '%Y-%m-%d' )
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
		state.mode = 'area'
		throw_if( 'source', source )
		state.source = source
		state.source = validate_source( state.source )
		state.area_coordinates = validate_area_coordinates( area_coordinates )
		state.day_range = validate_day_range( day_range )
		state.date = validate_date( date )

		throw_if( 'time', time )
		state.timeout = time
		state.params = { 'source': state.source, 'area_coordinates': state.area_coordinates,
				'day_range': state.day_range, 'date': state.date }
		state.url = (f'{state.base_url}/area/csv/{state.map_key}/'
		            f'{state.source}/{state.area_coordinates}/{state.day_range}')

		if state.date:
			state.url = f'{state.url}/{state.date}'

		request_csv( url=state.url, time=state.timeout )

		rows = csv_to_rows( state.payload )

		return package_response( rows )
	except Exception as e:
		raise
