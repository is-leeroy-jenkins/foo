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

class USGSEarthquakes( Fetcher ):
	"""USGS earthquake GeoJSON feed and event search adapter.

	Purpose:
	    Retrieve predefined earthquake summary feeds or filtered FDSN event searches, shape
	    GeoJSON features into rows, and package raw data and summary statistics.

	Attributes:
	    feed_url (Optional[str]): Base URL for predefined USGS summary feeds.
	    search_url (Optional[str]): FDSN event query endpoint.
	    mode (Optional[str]): Selected retrieval operation.
	    feed (Optional[str]): Selected summary-feed filename; cleared for search mode.
	    start_date (Optional[str]): Search interval start date or datetime.
	    end_date (Optional[str]): Search interval end date or datetime.
	    min_magnitude (Optional[float]): Minimum event magnitude filter.
	    max_magnitude (Optional[float]): Maximum event magnitude filter.
	    limit (Optional[int]): Requested search event limit.
	    order_by (Optional[str]): Search sort expression.
	    event_type (Optional[str]): Requested event type.
	    latitude (Optional[float]): Optional radial-search center latitude.
	    longitude (Optional[float]): Optional radial-search center longitude.
	    max_radius_km (Optional[float]): Optional radial-search radius in kilometers.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Dict[str, Any]]): Latest successful GeoJSON object.
	    result (Optional[Dict[str, Any]]): Latest packaged response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	feed_url: Optional[ str ]
	search_url: Optional[ str ]
	mode: Optional[ str ]
	feed: Optional[ str ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	min_magnitude: Optional[ float ]
	max_magnitude: Optional[ float ]
	limit: Optional[ int ]
	order_by: Optional[ str ]
	event_type: Optional[ str ]
	latitude: Optional[ float ]
	longitude: Optional[ float ]
	max_radius_km: Optional[ float ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure feed and FDSN search URLs, all-day feed, default search order and limit,
		    GeoJSON headers, and a twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.feed_url = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary'
		self.search_url = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
		self.mode = 'feed'
		self.feed = 'all_day.geojson'
		self.start_date = ''
		self.end_date = ''
		self.min_magnitude = None
		self.max_magnitude = None
		self.limit = 25
		self.order_by = 'time'
		self.event_type = 'earthquake'
		self.latitude = None
		self.longitude = None
		self.max_radius_km = None
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/geo+json, application/json',
				'User-Agent': self.agents }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'feed_url', 'search_url', 'mode', 'feed', 'start_date', 'end_date',
				'min_magnitude', 'max_magnitude', 'limit', 'order_by', 'event_type', 'latitude',
				'longitude', 'max_radius_km', 'params', 'payload', 'result', 'response', 'url',
				'timeout', 'agents', 'headers', 'validate_feed', 'validate_limit',
				'validate_magnitude', 'validate_order_by', 'validate_latitude',
				'validate_longitude', 'validate_radius', 'to_iso_date', 'epoch_millis_to_iso',
				'shape_feature_rows', 'summarize_features', 'package_response', 'fetch_feed',
				'fetch_search', 'fetch', 'create_schema' ]
	
	def validate_feed( self, feed: str ) -> str:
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
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_feed( self, feed: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the search event limit.

		Purpose:
		    Enforce the inclusive range from 1 through 20000.

		Args:
		    limit (int): Requested event count from 1 through 20000.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'limit', limit )

			if limit < 1 or limit > 20000:
				raise ValueError( 'limit must be between 1 and 20000.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_magnitude( self, name: str, value: float ) -> float:
		"""Validate an earthquake magnitude filter.

		Purpose:
		    Require a finite magnitude from zero through ten.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (float): Finite magnitude from 0 through 10.

		Returns:
		    float: Original accepted magnitude.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_magnitude( self, name: str, value: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_order_by( self, order_by: str ) -> str:
		"""Validate event ordering.

		Purpose:
		    Accept only supported time or magnitude sort expressions.

		Args:
		    order_by (str): time, time-asc, magnitude, or magnitude-asc.

		Returns:
		    str: Original accepted ordering expression.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_order_by( self, order_by: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_latitude( self, latitude: float ) -> float:
		"""Validate radial-search latitude.

		Purpose:
		    Require a finite latitude within geographic bounds.

		Args:
		    latitude (float): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted latitude.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_latitude( self, latitude: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_longitude( self, longitude: float ) -> float:
		"""Validate radial-search longitude.

		Purpose:
		    Require a finite longitude within geographic bounds.

		Args:
		    longitude (float): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted longitude.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_longitude( self, longitude: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def validate_radius( self, radius: float ) -> float:
		"""Validate radial-search distance.

		Purpose:
		    Require a finite radius from zero through 20001.6 kilometers.

		Args:
		    radius (float): Finite radius from 0 through 20001.6 km.

		Returns:
		    float: Original accepted radius.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'validate_radius( self, radius: float ) -> float'
			Logger( ).write( exception )
			raise exception
	
	def to_iso_date( self, value: str ) -> str:
		"""Trim a date argument.

		Purpose:
		    Check for a missing value and strip surrounding whitespace; ISO parsing occurs in
		    fetch_search.

		Args:
		    value (str): Nonblank date or datetime string.

		Returns:
		    str: Trimmed input string.

		Raises:
		    Error: Raised when validation or string processing fails.
		"""
		try:
			throw_if( 'date', value )
			return value.strip( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'to_iso_date( self, value: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def epoch_millis_to_iso( self, value: Any ) -> str:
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
	
	def shape_feature_rows( self, features: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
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
				event_time = self.epoch_millis_to_iso( properties.get( 'time' ) )
				updated_time = self.epoch_millis_to_iso( properties.get( 'updated' ) )
				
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'shape_feature_rows( self, features: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_features( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'summarize_features( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self ) -> Dict[ str, Any ]:
		"""Package the retained GeoJSON response.

		Purpose:
		    Extract metadata and features, shape event rows, calculate the summary, and retain raw
		    GeoJSON.

		Returns:
		    Dict[str, Any]: Mode, feed, URL, parameters, title, generation timestamp, count,
		        bounding box, summary, shaped rows, and raw GeoJSON.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			metadata = self.payload.get( 'metadata', { } ) or { }
			features = self.payload.get( 'features', [ ] ) or [ ]
			rows = self.shape_feature_rows( features )
			
			self.result = { 'mode': self.mode, 'feed': self.feed if self.mode == 'feed' else '',
					'url': self.url, 'params': self.params, 'title': metadata.get( 'title', '' ),
					'generated': metadata.get( 'generated', None ),
					'count': metadata.get( 'count', len( rows ) ),
					'bbox': self.payload.get( 'bbox', [ ] ),
					'summary': self.summarize_features( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = 'package_response( self ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_feed( self, feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:

			
			self.mode = 'feed'
			self.feed = self.validate_feed( feed )
			throw_if( 'time', time )
			self.timeout = time
			self.params = { }
			self.url = f'{self.feed_url}/{self.feed}'
			
			
			self.response = requests.get( url=self.url, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ) or self.payload.get( 'error' ):
				raise ValueError( 'USGS earthquake response must be a successful GeoJSON object.' )
			if not isinstance( self.payload.get( 'features' ), list ):
				raise ValueError( 'USGS earthquake response requires a features array.' )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = "fetch_feed( self, feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_search( self, start_date: str, end_date: str, min_magnitude: float=1.0,
			max_magnitude: float=10.0, limit: int=25, order_by: str='time',
			event_type: str='earthquake', latitude: float | None=None,
			longitude: float | None=None, max_radius_km: float | None=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'event_type', event_type )

			
			self.mode = 'search'
			self.feed = ''
			self.start_date = self.to_iso_date( start_date )
			self.end_date = self.to_iso_date( end_date )
			try:
				start_dt = dt.datetime.fromisoformat( self.start_date.replace( 'Z', '+00:00' ) )
				end_dt = dt.datetime.fromisoformat( self.end_date.replace( 'Z', '+00:00' ) )
			except ValueError as error:
				raise ValueError( 'start_date and end_date must be ISO 8601 dates.' ) from error
			if start_dt.tzinfo is None and end_dt.tzinfo is not None or start_dt.tzinfo is not None and end_dt.tzinfo is None:
				raise ValueError( 'start_date and end_date must use consistent timezones.' )
			if start_dt > end_dt:
				raise ValueError( 'start_date must precede or equal end_date.' )
			self.latitude = None
			self.longitude = None
			self.max_radius_km = None
			self.min_magnitude = self.validate_magnitude( 'min_magnitude', min_magnitude )
			self.max_magnitude = self.validate_magnitude( 'max_magnitude', max_magnitude )
			self.limit = self.validate_limit( limit )
			self.order_by = self.validate_order_by( order_by )
			self.event_type = event_type
			throw_if( 'time', time )
			self.timeout = time
			self.url = self.search_url
			
			if self.min_magnitude > self.max_magnitude:
				raise ValueError( 'min_magnitude must be less than or equal to max_magnitude.' )
			
			
			self.params = { 'format': 'geojson', 'starttime': self.start_date,
					'endtime': self.end_date, 'minmagnitude': self.min_magnitude,
					'maxmagnitude': self.max_magnitude, 'limit': self.limit,
					'orderby': self.order_by, 'eventtype': self.event_type }
			
			if (latitude is None) != (longitude is None):
				raise ValueError( 'latitude and longitude must both be supplied for radial '
				                  'search.' )
			
			if latitude is not None and longitude is not None:
				self.latitude = self.validate_latitude( latitude )
				self.longitude = self.validate_longitude( longitude )
				self.params[ 'latitude' ] = self.latitude
				self.params[ 'longitude' ] = self.longitude
			
			if max_radius_km is not None:
				if latitude is None or longitude is None:
					raise ValueError( 'max_radius_km requires both latitude and longitude.' )
				
				self.max_radius_km = self.validate_radius( max_radius_km )
				self.params[ 'maxradiuskm' ] = self.max_radius_km
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ) or self.payload.get( 'error' ):
				raise ValueError( 'USGS earthquake response must be a successful GeoJSON object.' )
			if not isinstance( self.payload.get( 'features' ), list ):
				raise ValueError( 'USGS earthquake response requires a features array.' )
			
			return self.package_response( )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = "fetch_search( self, start_date: str, end_date: str, min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str = 'earthquake', latitude: float | None = None, longitude: float | None = None, max_radius_km: float | None = None, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='feed', feed: str='all_day.geojson', start_date: str='',
			end_date: str='', min_magnitude: float=1.0, max_magnitude: float=10.0,
			limit: int=25, order_by: str='time', event_type: str='earthquake',
			latitude: float | None=None, longitude: float | None=None,
			max_radius_km: float | None=None, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an earthquake retrieval operation.

		Purpose:
		    Select feed or search mode and pass the applicable filters.

		Args:
		    mode (str): feed or search. Defaults to 'feed'.
		    feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
		        period hour, day, week, or month. Defaults to 'all_day.geojson'.
		    start_date (str): Nonblank ISO 8601 start date or datetime. Defaults to an empty string;
		        required in search mode.
		    end_date (str): Nonblank ISO 8601 end date or datetime, not earlier than start_date;
		        both dates must consistently include or omit timezone information. Defaults to an
		        empty string; required in search mode.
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'feed':
				return self.fetch_feed( feed=feed, time=time )
			
			if self.mode == 'search':
				return self.fetch_search( start_date=start_date, end_date=end_date,
					min_magnitude=min_magnitude, max_magnitude=max_magnitude, limit=limit,
					order_by=order_by, event_type=event_type, latitude=latitude,
					longitude=longitude, max_radius_km=max_radius_km, time=time )
			
			raise ValueError( "Unsupported USGS Earthquakes mode. Use 'feed' or 'search'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSEarthquakes'
			exception.method = "fetch( self, mode: str='feed', feed: str='all_day.geojson', start_date: str='', end_date: str='', min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str='earthquake', latitude: float | None = None, longitude: float | None = None, max_radius_km: float | None = None, time: int=20 ) -> Dict[ str, Any ] | None"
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
		    parameters (dict): Nonempty parameter-property definitions.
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
			exception.cause = 'USGSEarthquakes'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
