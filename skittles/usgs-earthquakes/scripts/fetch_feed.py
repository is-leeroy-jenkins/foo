"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_feed.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_feed.py' company='Terry D. Eppler'>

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
    fetch_feed.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import datetime as dt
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

def fetch_feed( feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a predefined earthquake feed.

	Purpose:
	    Validate the feed filename, request the summary feed, require a successful GeoJSON
	    object with a features list, and package the result.

	Args:
	    feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
	        period hour, day, week, or month. Defaults to 'all_day.geojson'.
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

	def validate_feed( feed: str ) -> str:
		"""Validate a predefined feed filename.

		Purpose:
		    Accept only the predefined combinations of magnitude/category prefix and hour, day,
		    week, or month periods.

		Args:
		    feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
		        period hour, day, week, or month.

		Returns:
		    str: Original accepted feed filename.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'feed', feed )

			value = feed
			allowed = { 'all_hour.geojson', 'all_day.geojson', 'all_week.geojson',
					'all_month.geojson', 'significant_hour.geojson', 'significant_day.geojson',
					'significant_week.geojson', 'significant_month.geojson', '4.5_hour.geojson',
					'4.5_day.geojson', '4.5_week.geojson', '4.5_month.geojson', '2.5_hour.geojson',
					'2.5_day.geojson', '2.5_week.geojson', '2.5_month.geojson', '1.0_hour.geojson',
					'1.0_day.geojson', '1.0_week.geojson', '1.0_month.geojson' }

			if value not in allowed:
				raise ValueError( f'Unsupported USGS earthquake feed: {value}' )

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


		state.mode = 'feed'
		state.feed = validate_feed( feed )
		throw_if( 'time', time )
		state.timeout = time
		state.params = { }
		state.url = f'{state.feed_url}/{state.feed}'


		state.response = requests.get( url=state.url, headers=state.headers,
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
