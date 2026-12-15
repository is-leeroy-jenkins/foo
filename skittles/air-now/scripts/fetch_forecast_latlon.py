"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_forecast_latlon.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_forecast_latlon.py' company='Terry D. Eppler'>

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
    fetch_forecast_latlon.py — AirNow skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_forecast_latlon( latitude: float, longitude: float, date: str, distance: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve forecasts by coordinates.

	Purpose:
	    Validate geographic coordinates and positive integer distance, trim the required
	    forecast date, request forecasts, and package the records.

	Args:
	    latitude (float): Finite latitude from -90 through 90 degrees; booleans are rejected.
	    longitude (float): Finite longitude from -180 through 180 degrees; booleans are
	        rejected.
	    date (str): Nonblank forecast date string, trimmed before submission; no calendar
	        parsing is performed.
	    distance (int): Positive integer search distance passed to AirNow; booleans are
	        rejected. Defaults to 25.
	    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	        Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
	        rows, and raw record list.

	Raises:
	    Exception: Raised when argument validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://www.airnowapi.org/aq'
	state.api_key = os.getenv( 'AIRNOW_API_KEY' )
	state.mode = 'current-zip'
	state.params = { }
	state.payload = [ ]
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.endpoint = None
	state.zip_code = None
	state.latitude = None
	state.longitude = None
	state.date = None
	state.distance = None
	state.response = None
	state.result = { }
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an AirNow observation or forecast request.

		Purpose:
		    Validate endpoint, positive integer timeout and optional dictionary; omit None and blank
		    strings, attach format and API_KEY, issue a GET request, and require a list of
		    dictionaries.

		Args:
		    endpoint (str): Nonblank relative AirNow API endpoint path.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters excluding API_KEY, and raw record
		        list.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )


			state.endpoint = endpoint.strip( )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }

			for key, value in (params or { }).items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			state.params[ 'format' ] = 'application/json'
			state.params[ 'API_KEY' ] = state.api_key

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )

			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, list ) or any( not isinstance( item, dict ) for item in state.payload ):
				raise ValueError( 'AirNow returned an invalid observation or forecast payload.' )
			state.result = { 'url': state.url, 'params': { key: value for key, value in state.params.items( ) if key != 'API_KEY' }, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def package_response( ) -> Dict[ str, Any ]:
		"""Package the latest AirNow records.

		Purpose:
		    Extract raw records from the current result, shape and summarize them, and return
		    request metadata without API_KEY.

		Returns:
		    Dict[str, Any]: Mode, URL, request parameters excluding API_KEY, AQI summary, shaped
		        rows, and raw record list.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			records = state.result.get( 'raw', [ ] ) if isinstance( state.result, dict ) else [ ]
			records = records or [ ]
			rows = shape_rows( records )

			state.result = { 'mode': state.mode, 'url': state.url,
					'params': { key: value for key, value in state.params.items( ) if key != 'API_KEY' },
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': records }

			return state.result

		except Exception as e:
			raise

	def shape_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape AirNow observation or forecast records.

		Purpose:
		    Extract observed date and hour, reporting area, state, coordinates, pollutant, AQI,
		    category name, action day, and discussion.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Display-oriented air-quality rows.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				category = item.get( 'Category', { } ) or { }
				category_name = category.get( 'Name', '' ) if isinstance( category, dict ) else ''

				rows.append( { 'Date Observed': item.get( 'DateObserved', '' ),
						'Hour Observed': item.get( 'HourObserved', '' ),
						'Local Time Zone': item.get( 'LocalTimeZone', '' ),
						'Reporting Area': item.get( 'ReportingArea', '' ),
						'State Code': item.get( 'StateCode', '' ),
						'Latitude': item.get( 'Latitude', None ),
						'Longitude': item.get( 'Longitude', None ),
						'Parameter Name': item.get( 'ParameterName', '' ),
						'AQI': item.get( 'AQI', None ), 'Category': category_name,
						'Action Day': item.get( 'ActionDay', '' ),
						'Discussion': item.get( 'Discussion', '' ) } )

			return rows

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize air-quality rows.

		Purpose:
		    Count rows, retain the first nonempty reporting area, and find the maximum convertible
		    AQI with its associated pollutant and category.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, max_aqi, dominant_parameter, top_category, and reporting_area.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			max_aqi = None
			dominant_parameter = ''
			top_category = ''
			reporting_area = ''

			for row in rows or [ ]:
				if not reporting_area and row.get( 'Reporting Area', '' ):
					reporting_area = str( row.get( 'Reporting Area', '' ) )

				aqi_value = row.get( 'AQI', None )

				try:
					if aqi_value is not None:
						if max_aqi is None or float( aqi_value ) > float( max_aqi ):
							max_aqi = float( aqi_value )
							dominant_parameter = str( row.get( 'Parameter Name', '' ) or '' )
							top_category = str( row.get( 'Category', '' ) or '' )

				except Exception:
					pass

			return { 'count': count, 'max_aqi': max_aqi, 'dominant_parameter': dominant_parameter,
					'top_category': top_category, 'reporting_area': reporting_area }

		except Exception as e:
			raise

	try:
		throw_if( 'latitude', latitude )
		throw_if( 'longitude', longitude )
		throw_if( 'date', date )
		throw_if( 'distance', distance )


		state.mode = 'forecast-latlon'
		state.latitude = latitude
		state.longitude = longitude
		if isinstance( state.latitude, bool ) or not (math.isfinite( state.latitude ) and -90 <= state.latitude <= 90):
			raise ValueError( 'latitude must be finite and between -90 and 90.' )
		if isinstance( state.longitude, bool ) or not (math.isfinite( state.longitude ) and -180 <= state.longitude <= 180):
			raise ValueError( 'longitude must be finite and between -180 and 180.' )
		state.date = date.strip( )
		state.distance = distance
		if type( state.distance ) is not int or state.distance < 1:
			raise ValueError( 'distance must be a positive integer.' )
		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='forecast/latLong/', params={ 'latitude': state.latitude,
				'longitude': state.longitude, 'date': state.date,
				'distance': state.distance }, time=state.timeout )

		return package_response( )

	except Exception as e:
		raise
