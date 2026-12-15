"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_search.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_search.py' company='Terry D. Eppler'>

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
    fetch_search.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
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

def fetch_search( start_date: str, end_date: str, min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str='earthquake', latitude: float | None=None, longitude: float | None=None, max_radius_km: float | None=None, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search USGS earthquake events.

	Purpose:
	    Parse and compare date bounds, validate magnitude and ordering filters, require paired
	    radial coordinates when supplied, request GeoJSON, and package its features.

	Args:
	    start_date (str): Nonblank ISO 8601 start date or datetime.
	    end_date (str): Nonblank ISO 8601 end date or datetime, not earlier than start_date;
	        both dates must consistently include or omit timezone information.
	    min_magnitude (float): Finite minimum magnitude from 0 through 10. Defaults to 1.0.
	    max_magnitude (float): Finite maximum magnitude from 0 through 10, at least
	        min_magnitude. Defaults to 10.0.
	    limit (int): Requested event count from 1 through 20000. Defaults to 25.
	    order_by (str): time, time-asc, magnitude, or magnitude-asc. Defaults to 'time'.
	    event_type (str): Nonblank event type passed to USGS. Defaults to 'earthquake'.
	    latitude (float | None): Finite radial-search latitude from -90 through 90 degrees;
	        supply with longitude. Defaults to None.
	    longitude (float | None): Finite radial-search longitude from -180 through 180 degrees;
	        supply with latitude. Defaults to None.
	    max_radius_km (float | None): Finite radial-search radius from 0 through 20001.6 km;
	        requires both coordinates. Defaults to None.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, feed, URL, parameters, title, generation timestamp, count,
	        bounding box, summary, shaped rows, and raw GeoJSON.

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
	state.feed_url = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary'
	state.search_url = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
	state.mode = 'feed'
	state.feed = 'all_day.geojson'
	state.start_date = ''
	state.end_date = ''
	state.min_magnitude = None
	state.max_magnitude = None
	state.limit = 25
	state.order_by = 'time'
	state.event_type = 'earthquake'
	state.latitude = None
	state.longitude = None
	state.max_radius_km = None
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/geo+json, application/json',
			'User-Agent': state.agents }

	def to_iso_date( value: str ) -> str:
		"""Trim a date argument.

		Purpose:
		    Check for a missing value and strip surrounding whitespace; ISO parsing occurs in
		    fetch_search.

		Args:
		    value (str): Nonblank date or datetime string.

		Returns:
		    str: Trimmed input string.

		Raises:
		    Exception: Raised when validation or string processing fails.
		"""
		try:
			throw_if( 'date', value )
			return value.strip( )

		except Exception as e:
			raise

	def validate_magnitude( name: str, value: float ) -> float:
		"""Validate an earthquake magnitude filter.

		Purpose:
		    Require a finite magnitude from zero through ten.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite magnitude from 0 through 10.

		Returns:
		    float: Original accepted magnitude.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'name', name )
			throw_if( name, value )

			number = value
			if not math.isfinite( number ):
				raise ValueError( 'validate_magnitude must be finite.' )
			if number < 0.0 or number > 10.0:
				raise ValueError( f'{name} must be between 0.0 and 10.0.' )

			return number

		except Exception as e:
			raise

	def validate_limit( limit: int ) -> int:
		"""Validate the search event limit.

		Purpose:
		    Enforce the inclusive range from 1 through 20000.

		Args:
		    limit (int): Requested event count from 1 through 20000.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'limit', limit )

			if limit < 1 or limit > 20000:
				raise ValueError( 'limit must be between 1 and 20000.' )

			return limit

		except Exception as e:
			raise

	def validate_order_by( order_by: str ) -> str:
		"""Validate event ordering.

		Purpose:
		    Accept only supported time or magnitude sort expressions.

		Args:
		    order_by (str): time, time-asc, magnitude, or magnitude-asc.

		Returns:
		    str: Original accepted ordering expression.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'order_by', order_by )

			value = order_by
			allowed = { 'time', 'time-asc', 'magnitude', 'magnitude-asc' }

			if value not in allowed:
				raise ValueError( "order_by must be 'time', 'time-asc', 'magnitude', or "
				                  "'magnitude-asc'." )

			return value

		except Exception as e:
			raise

	def validate_latitude( latitude: float ) -> float:
		"""Validate radial-search latitude.

		Purpose:
		    Require a finite latitude within geographic bounds.

		Args:
		    latitude (float): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted latitude.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'latitude', latitude )

			value = latitude
			if not math.isfinite( value ):
				raise ValueError( 'validate_latitude must be finite.' )
			if value < -90.0 or value > 90.0:
				raise ValueError( 'latitude must be between -90 and 90.' )

			return value

		except Exception as e:
			raise

	def validate_longitude( longitude: float ) -> float:
		"""Validate radial-search longitude.

		Purpose:
		    Require a finite longitude within geographic bounds.

		Args:
		    longitude (float): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted longitude.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'longitude', longitude )

			value = longitude
			if not math.isfinite( value ):
				raise ValueError( 'validate_longitude must be finite.' )
			if value < -180.0 or value > 180.0:
				raise ValueError( 'longitude must be between -180 and 180.' )

			return value

		except Exception as e:
			raise

	def validate_radius( radius: float ) -> float:
		"""Validate radial-search distance.

		Purpose:
		    Require a finite radius from zero through 20001.6 kilometers.

		Args:
		    radius (float): Finite radius from 0 through 20001.6 km.

		Returns:
		    float: Original accepted radius.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'max_radius_km', radius )

			value = radius
			if not math.isfinite( value ):
				raise ValueError( 'validate_radius must be finite.' )
			if value < 0.0 or value > 20001.6:
				raise ValueError( 'max_radius_km must be between 0.0 and 20001.6.' )

			return value

		except Exception as e:
			raise

	def package_response( ) -> Dict[ str, Any ]:
		"""Package the retained GeoJSON response.

		Purpose:
		    Extract metadata and features, shape event rows, calculate the summary, and retain raw
		    GeoJSON.

		Returns:
		    Dict[str, Any]: Mode, feed, URL, parameters, title, generation timestamp, count,
		        bounding box, summary, shaped rows, and raw GeoJSON.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			metadata = state.payload.get( 'metadata', { } ) or { }
			features = state.payload.get( 'features', [ ] ) or [ ]
			rows = shape_feature_rows( features )

			state.result = { 'mode': state.mode, 'feed': state.feed if state.mode == 'feed' else '',
					'url': state.url, 'params': state.params, 'title': metadata.get( 'title', '' ),
					'generated': metadata.get( 'generated', None ),
					'count': metadata.get( 'count', len( rows ) ),
					'bbox': state.payload.get( 'bbox', [ ] ),
					'summary': summarize_features( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def shape_feature_rows( features: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape earthquake GeoJSON features.

		Purpose:
		    Extract event properties, longitude, latitude, depth, and UTC timestamps into
		    display-oriented dictionaries.

		Args:
		    features (List[Dict[str, Any]]): GeoJSON feature dictionaries.

		Returns:
		    List[Dict[str, Any]]: Event rows containing identifiers, magnitude, location, times,
		        alert, status, tsunami flag, felt reports, depth, coordinates, event type, and URL.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for feature in features or [ ]:
				properties = feature.get( 'properties', { } ) or { }
				geometry = feature.get( 'geometry', { } ) or { }
				coordinates = geometry.get( 'coordinates', [ ] ) or [ ]

				longitude = coordinates[ 0 ] if len( coordinates ) > 0 else None
				latitude = coordinates[ 1 ] if len( coordinates ) > 1 else None
				depth = coordinates[ 2 ] if len( coordinates ) > 2 else None
				event_time = epoch_millis_to_iso( properties.get( 'time' ) )
				updated_time = epoch_millis_to_iso( properties.get( 'updated' ) )

				rows.append( { 'Id': feature.get( 'id', '' ),
						'Magnitude': properties.get( 'mag', None ),
						'Place': properties.get( 'place', '' ), 'Time': event_time,
						'Updated': updated_time, 'Alert': properties.get( 'alert', '' ),
						'Status': properties.get( 'status', '' ),
						'Tsunami': properties.get( 'tsunami', None ),
						'Felt Reports': properties.get( 'felt', None ), 'Depth (km)': depth,
						'Latitude': latitude, 'Longitude': longitude,
						'Event Type': properties.get( 'type', '' ),
						'URL': properties.get( 'url', '' ) } )

			return rows

		except Exception as e:
			raise

	def epoch_millis_to_iso( value: Any ) -> str:
		"""Convert an epoch timestamp to UTC ISO text.

		Purpose:
		    Convert milliseconds since the Unix epoch to seconds and produce a timezone-aware UTC
		    ISO string; return an empty string on missing or invalid input.

		Args:
		    value (Any): Epoch milliseconds convertible to float, or None.

		Returns:
		    str: UTC ISO 8601 datetime or an empty string.
		"""
		try:
			if value is None:
				return ''

			return dt.datetime.fromtimestamp( float( value ) / 1000.0, tz=dt.timezone.utc
			).isoformat( )

		except Exception:
			return ''

	def summarize_features( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped earthquake rows.

		Purpose:
		    Count rows, find the greatest convertible magnitude and associated place, and retain the
		    first nonempty event time encountered.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, maximum magnitude, strongest place, and most_recent (first
		        nonempty event time, not necessarily chronological maximum).

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			max_magnitude = None
			strongest_place = ''
			most_recent = ''

			for row in rows or [ ]:
				magnitude = row.get( 'Magnitude', None )

				if magnitude is not None:
					try:
						if max_magnitude is None or float( magnitude ) > float( max_magnitude ):
							max_magnitude = float( magnitude )
							strongest_place = str( row.get( 'Place', '' ) )
					except Exception:
						pass

				if not most_recent and row.get( 'Time', '' ):
					most_recent = str( row.get( 'Time', '' ) )

			return { 'count': count, 'max_magnitude': max_magnitude,
					'strongest_place': strongest_place, 'most_recent': most_recent }

		except Exception as e:
			raise

	try:
		throw_if( 'event_type', event_type )


		state.mode = 'search'
		state.feed = ''
		state.start_date = to_iso_date( start_date )
		state.end_date = to_iso_date( end_date )
		try:
			start_dt = dt.datetime.fromisoformat( state.start_date.replace( 'Z', '+00:00' ) )
			end_dt = dt.datetime.fromisoformat( state.end_date.replace( 'Z', '+00:00' ) )
		except ValueError as error:
			raise ValueError( 'start_date and end_date must be ISO 8601 dates.' ) from error
		if start_dt.tzinfo is None and end_dt.tzinfo is not None or start_dt.tzinfo is not None and end_dt.tzinfo is None:
			raise ValueError( 'start_date and end_date must use consistent timezones.' )
		if start_dt > end_dt:
			raise ValueError( 'start_date must precede or equal end_date.' )
		state.latitude = None
		state.longitude = None
		state.max_radius_km = None
		state.min_magnitude = validate_magnitude( 'min_magnitude', min_magnitude )
		state.max_magnitude = validate_magnitude( 'max_magnitude', max_magnitude )
		state.limit = validate_limit( limit )
		state.order_by = validate_order_by( order_by )
		state.event_type = event_type
		throw_if( 'time', time )
		state.timeout = time
		state.url = state.search_url

		if state.min_magnitude > state.max_magnitude:
			raise ValueError( 'min_magnitude must be less than or equal to max_magnitude.' )


		state.params = { 'format': 'geojson', 'starttime': state.start_date,
				'endtime': state.end_date, 'minmagnitude': state.min_magnitude,
				'maxmagnitude': state.max_magnitude, 'limit': state.limit,
				'orderby': state.order_by, 'eventtype': state.event_type }

		if (latitude is None) != (longitude is None):
			raise ValueError( 'latitude and longitude must both be supplied for radial '
			                  'search.' )

		if latitude is not None and longitude is not None:
			state.latitude = validate_latitude( latitude )
			state.longitude = validate_longitude( longitude )
			state.params[ 'latitude' ] = state.latitude
			state.params[ 'longitude' ] = state.longitude

		if max_radius_km is not None:
			if latitude is None or longitude is None:
				raise ValueError( 'max_radius_km requires both latitude and longitude.' )

			state.max_radius_km = validate_radius( max_radius_km )
			state.params[ 'maxradiuskm' ] = state.max_radius_km

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )
		state.response.raise_for_status( )

		state.payload = state.response.json( )
		if not isinstance( state.payload, dict ) or state.payload.get( 'error' ):
			raise ValueError( 'USGS earthquake response must be a successful GeoJSON object.' )
		if not isinstance( state.payload.get( 'features' ), list ):
			raise ValueError( 'USGS earthquake response requires a features array.' )

		return package_response( )

	except Exception as e:
		raise
