"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_events.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_events.py' company='Terry D. Eppler'>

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
    fetch_events.py — EoNet skill tool.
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

def fetch_events( source: str='', category: str='', status: str='open', limit: int=25, days: int=30,
		start_date: str='', end_date: str='', bbox: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve EONET natural events.

	Purpose:
	    Validate status, integer limit and lookback, optional date pair and bounding box, submit
	    event filters including days even when explicit dates are supplied, and package shaped
	    events.

	Args:
	    source (str): Optional event source filter. Defaults to an empty string.
	    category (str): Optional event category filter. Defaults to an empty string.
	    status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
	        'open'.
	    limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
	        25.
	    days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
	        to 30.
	    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
	        Defaults to an empty string.
	    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
	        Defaults to an empty string.
	    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
	        longitude within -180 through 180 and latitude within -90 through 90, with strictly
	        increasing west-to-east and south-to-north bounds. Defaults to an empty string.
	    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
	        Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
	        provider data.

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
	state.base_url = 'https://eonet.gsfc.nasa.gov/api/v3'
	state.mode = 'events'
	state.endpoint = None
	state.source = ''
	state.category = ''
	state.status = 'open'
	state.limit = 25
	state.days = 30
	state.start_date = ''
	state.end_date = ''
	state.bbox = ''
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	def validate_status( status: str ) -> str:
		"""Validate an event status.

		Purpose:
		    Trim and lowercase the status, then accept open, closed, or all.

		Args:
		    status (str): open, closed, or all; trimmed and converted to lowercase.

		Returns:
		    str: Normalized accepted status.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'status', status )

			value = status.strip( ).lower( )
			allowed = { 'open', 'closed', 'all' }

			if value not in allowed:
				raise ValueError( "status must be 'open', 'closed', or 'all'." )

			return value

		except Exception as e:
			raise

	def validate_limit( limit: int ) -> int:
		"""Validate the event limit.

		Purpose:
		    Require an integer from 1 through 500, excluding booleans.

		Args:
		    limit (int): Integer record limit from 1 through 500; booleans are rejected.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'limit', limit )

			if type( limit ) is not int or limit < 1 or limit > 500:
				raise ValueError( 'limit must be between 1 and 500.' )

			return limit

		except Exception as e:
			raise

	def validate_days( days: int ) -> int:
		"""Validate the event lookback period.

		Purpose:
		    Require an integer from 1 through 3650, excluding booleans.

		Args:
		    days (int): Integer lookback period from 1 through 3650; booleans are rejected.

		Returns:
		    int: Original accepted lookback period.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'days', days )

			value = days
			if type( value ) is not int or value < 1 or value > 3650:
				raise ValueError( 'days must be between 1 and 3650.' )

			return value

		except Exception as e:
			raise

	def validate_date_pair( start_date: str='', end_date: str='' ) -> Tuple[ str, str ]:
		"""Validate optional EONET date bounds.

		Purpose:
		    Trim both dates, require both or neither, parse nonempty dates using YYYY-MM-DD, and
		    reject reversed intervals.

		Args:
		    start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
		        Defaults to an empty string.
		    end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
		        Defaults to an empty string.

		Returns:
		    Tuple[str, str]: Trimmed start and end values, both empty when omitted.

		Raises:
		    Exception: Raised when dates are incomplete, invalid, or reversed.
		"""
		try:
			start_value = ( start_date or '' ).strip( )
			end_value = ( end_date or '' ).strip( )

			if ( start_value != '' ) != ( end_value != '' ):
				raise ValueError( 'start_date and end_date must either both be supplied or both be '
				                  'blank.' )

			if start_value and end_value:
				try:
					start_time = dt.datetime.strptime( start_value, '%Y-%m-%d' )
					end_time = dt.datetime.strptime( end_value, '%Y-%m-%d' )
				except ValueError as exc:
					raise ValueError( 'EONET dates must use valid YYYY-MM-DD values.' ) from exc
				if start_time > end_time:
					raise ValueError( 'start_date must be on or before end_date.' )

			return start_value, end_value

		except Exception as e:
			raise

	def validate_bbox( bbox: str ) -> str:
		"""Validate and serialize EONET bounding coordinates.

		Purpose:
		    Allow empty bounds; otherwise parse four finite values in EONET coordinate order,
		    enforce geographic ranges and strict axis ordering, and serialize the numeric values.

		Args:
		    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
		        longitude within -180 through 180 and latitude within -90 through 90, with strictly
		        increasing west-to-east and south-to-north bounds.

		Returns:
		    str: Comma-separated floating-point bounds in EONET order, or an empty string.

		Raises:
		    Exception: Raised when bounding coordinates cannot be parsed or violate constraints.
		"""
		try:
			value = ( bbox or '' ).strip( )

			if not value:
				return ''

			parts = [ part.strip( ) for part in value.split( ',' ) ]

			if len( parts ) != 4:
				raise ValueError( 'bbox must use min_lon,max_lat,max_lon,min_lat format.' )

			numbers = [ float( part ) for part in parts ]
			if not all( math.isfinite( number ) for number in numbers ):
				raise ValueError( 'bbox coordinates must be finite.' )
			min_lon, max_lat, max_lon, min_lat = numbers

			if min_lon < -180.0 or min_lon > 180.0:
				raise ValueError( 'bbox min_lon must be between -180 and 180.' )

			if max_lon < -180.0 or max_lon > 180.0:
				raise ValueError( 'bbox max_lon must be between -180 and 180.' )

			if min_lat < -90.0 or min_lat > 90.0:
				raise ValueError( 'bbox min_lat must be between -90 and 90.' )

			if max_lat < -90.0 or max_lat > 90.0:
				raise ValueError( 'bbox max_lat must be between -90 and 90.' )

			if min_lon >= max_lon:
				raise ValueError( 'bbox min_lon must be less than max_lon.' )

			if min_lat >= max_lat:
				raise ValueError( 'bbox min_lat must be less than max_lat.' )

			return ','.join( [ str( number ) for number in numbers ] )

		except Exception as e:
			raise

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an EONET API request.

		Purpose:
		    Validate endpoint, optional parameter dictionary and positive integer timeout; omit None
		    and blank strings, issue a GET request, reject provider errors, and require the
		    endpoint-specific list of dictionaries.

		Args:
		    endpoint (str): events or categories.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
		        Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw decoded response.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

			state.endpoint = validate_endpoint( endpoint )
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			state.timeout = time
			state.url = f'{state.base_url}/{state.endpoint}'
			state.params = { }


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
				raise ValueError( 'EONET returned an invalid JSON object.' )
			if state.payload.get( 'error' ) or state.payload.get( 'errors' ):
				raise ValueError( 'EONET reported a provider error.' )
			record_key = 'events' if state.endpoint == 'events' else 'categories'
			if not isinstance( state.payload.get( record_key ), list ) or any( not isinstance( item, dict ) for item in state.payload[ record_key ] ):
				raise ValueError( 'EONET returned an invalid record collection.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
		"""Validate an EONET endpoint.

		Purpose:
		    Trim and lowercase the endpoint, then accept only events or categories.

		Args:
		    endpoint (str): events or categories.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'endpoint', endpoint )

			value = endpoint.strip( ).lower( )
			allowed = { 'events', 'categories' }

			if value not in allowed:
				raise ValueError( "endpoint must be 'events' or 'categories'." )

			return value

		except Exception as e:
			raise

	def shape_event_rows( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape EONET natural-event records.

		Purpose:
		    Extract event metadata and derive status from the closed date. Use the last geometry
		    list entry and extract coordinates only for point geometry.

		Args:
		    records (List[Dict[str, Any]]): Decoded provider record dictionaries.

		Returns:
		    List[Dict[str, Any]]: Event IDs, titles, status, closed dates, categories, sources,
		        geometry counts and metadata, point coordinates, links, and descriptions.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				categories = item.get( 'categories', [ ] ) or [ ]
				sources = item.get( 'sources', [ ] ) or [ ]
				geometry = item.get( 'geometry', [ ] ) or [ ]
				last_geometry = geometry[ -1 ] if isinstance( geometry, list ) and geometry else { }
				if not isinstance( last_geometry, dict ):
					last_geometry = { }
				coordinates = last_geometry.get( 'coordinates', [ ] ) or [ ]
				geometry_type = str( last_geometry.get( 'type', '' ) or '' )
				latitude = None
				longitude = None

				if geometry_type.lower( ) == 'point' and isinstance( coordinates, list ):
					longitude = coordinates[ 0 ] if len( coordinates ) > 0 else None
					latitude = coordinates[ 1 ] if len( coordinates ) > 1 else None

				category_titles = ', '.join( [
						str( category.get( 'title', category.get( 'id', '' ) ) ) for category in
						categories if isinstance( category, dict ) ] )
				source_ids = ', '.join( [ str( source.get( 'id', source.get( 'title', '' ) ) ) for
						source in sources if isinstance( source, dict ) ] )
				closed_date = str( item.get( 'closed', '' ) or '' )
				status = 'closed' if closed_date else 'open'

				rows.append( { 'Id': item.get( 'id', '' ), 'Title': item.get( 'title', '' ),
						'Status': status, 'Closed Date': closed_date, 'Categories':
							category_titles,
						'Sources': source_ids, 'Geometry Count': len( geometry ) if isinstance( geometry, list ) else 0,
						'Last Geometry Type': geometry_type,
						'Last Geometry Date': last_geometry.get( 'date', '' ), 'Latitude':
							latitude,
						'Longitude': longitude, 'Link': item.get( 'link', '' ),
						'Description': item.get( 'description', '' ) } )

			return rows

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped provider records.

		Purpose:
		    Combine the retained operation and request metadata with row summary statistics, shaped
		    rows, and the raw response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped EONET records.

		Purpose:
		    Count rows, count rows with open status, and retain the first title and categories.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, open_count, first_title, and first_categories.

		Raises:
		    Exception: Raised when argument validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			open_count = 0
			first_title = ''
			first_categories = ''

			for row in rows or [ ]:
				if str( row.get( 'Status', '' ) ).lower( ) == 'open':
					open_count += 1

			if rows:
				first_title = str( rows[ 0 ].get( 'Title', '' ) or '' )
				first_categories = str( rows[ 0 ].get( 'Categories', '' ) or '' )

			return { 'count': count, 'open_count': open_count, 'first_title': first_title,
					'first_categories': first_categories }

		except Exception as e:
			raise

	try:
		throw_if( 'status', status )
		throw_if( 'limit', limit )
		throw_if( 'days', days )


		state.mode = 'events'
		state.source = ( source or '' ).strip( )
		state.category = ( category or '' ).strip( )
		state.status = validate_status( status )
		state.limit = validate_limit( limit )
		state.days = validate_days( days )
		state.start_date, state.end_date = validate_date_pair( start_date=start_date,
			end_date=end_date )
		state.bbox = validate_bbox( bbox )
		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='events', params={ 'source': state.source,
				'category': state.category, 'status': state.status, 'limit': state.limit,
				'days': state.days, 'start': state.start_date, 'end': state.end_date,
				'bbox': state.bbox }, time=state.timeout )

		records = (
				state.payload.get( 'events', [ ] ) if isinstance( state.payload, dict ) else [ ])
		rows = shape_event_rows( records )

		return package_response( rows )

	except Exception as e:
		raise
