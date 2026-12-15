"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_latest_continuous.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_latest_continuous.py' company='Terry D. Eppler'>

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
    fetch_latest_continuous.py — USGSWaterData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch_latest_continuous( monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve latest continuous observations.

	Purpose:
	    Request the latest-continuous collection using a required monitoring location
	    identifier, optional parameter code and validated limit, then shape latest observation
	    records.

	Args:
	    monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
	        string; required for time-series metadata and latest-value modes.
	    parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
	        string.
	    limit (int): Requested row limit from 1 through 10000. Defaults to 25.
	    time (int): HTTP request timeout in seconds. Defaults to 20.

	Returns:
	    Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
	        rows, and raw provider payload.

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
	state.api_key = os.getenv( 'USGS_WATERDATA_API_KEY' ) or os.getenv( 'USGS_API_KEY' )
	state.base_url = 'https://api.waterdata.usgs.gov/ogcapi/v0/collections'
	state.mode = 'monitoring-locations'
	state.collection = None
	state.monitoring_location_id = ''
	state.state_code = ''
	state.county_code = ''
	state.site_type = ''
	state.parameter_code = ''
	state.limit = 25
	state.params = { }
	state.payload = { }
	state.result = { }
	state.response = None
	state.url = None
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.headers = { 'Accept': 'application/json', 'User-Agent': state.agents }

	if state.api_key:
		state.headers[ 'X-API-Key' ] = state.api_key

	def validate_parameter_code( parameter_code: str ) -> str:
		"""Validate an optional parameter code.

		Purpose:
		    Accept a blank value or a truthy string matching exactly five digits; return the
		    original value.

		Args:
		    parameter_code (str): Optional five-digit USGS parameter code.

		Returns:
		    str: Original accepted parameter code.

		Raises:
		    Exception: Raised when a nonblank code does not match the required format.
		"""
		try:
			value = parameter_code

			if value and not re.fullmatch( r'\d{5}', value ):
				raise ValueError( 'parameter_code must be a 5-digit USGS parameter code.' )

			return value

		except Exception as e:
			raise

	def validate_limit( limit: int ) -> int:
		"""Validate the requested record limit.

		Purpose:
		    Enforce the inclusive range from 1 through 10000.

		Args:
		    limit (int): Requested row limit from 1 through 10000.

		Returns:
		    int: Original accepted record limit.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:


			throw_if( 'limit', limit )

			if limit < 1 or limit > 10000:
				raise ValueError( 'limit must be between 1 and 10000.' )

			return limit

		except Exception as e:
			raise

	def request( collection: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Execute a collection items request.

		Purpose:
		    Validate collection and parameters, omit None and blank string values, attach the
		    configured key header, request JSON, and reject non-object payloads and recognized
		    provider error responses.

		Args:
		    collection (str): monitoring-locations, time-series-metadata, latest-continuous, or
		        latest-daily.
		    params (Dict[str, Any]): Nonempty collection query parameter dictionary.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Endpoint URL, submitted parameters, and raw JSON object.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'collection', collection )
			throw_if( 'params', params )


			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			state.collection = validate_collection( collection )
			throw_if( 'time', time )
			state.timeout = time
			state.url = f'{state.base_url}/{state.collection}/items'
			state.params = { }


			for key, value in params.items( ):
				if value is None:
					continue

				if isinstance( value, str ) and not value.strip( ):
					continue

				state.params[ key ] = value

			if state.api_key:
				state.headers[ 'X-API-Key' ] = state.api_key

			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ):
				raise ValueError( 'USGS Water Data response must be a JSON object.' )
			if state.payload.get( 'error' ) or state.payload.get( 'type' ) == 'https://www.opengis.net/def/exceptions/ogcapi-features-1/1.0':
				raise ValueError( str( state.payload.get( 'detail', state.payload.get( 'error', 'USGS Water Data API request failed.' ) ) ) )
			if isinstance( state.payload.get( 'status' ), int ) and state.payload[ 'status' ] >= 400:
				raise ValueError( 'USGS Water Data API returned an error status.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_collection( collection: str ) -> str:
		"""Validate an OGC collection identifier.

		Purpose:
		    Accept only the four supported monitoring and observation collection identifiers.

		Args:
		    collection (str): monitoring-locations, time-series-metadata, latest-continuous, or
		        latest-daily.

		Returns:
		    str: Original accepted collection identifier.

		Raises:
		    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'collection', collection )

			value = collection
			allowed = { 'monitoring-locations', 'time-series-metadata', 'latest-continuous',
					'latest-daily' }

			if value not in allowed:
				raise ValueError( 'Unsupported USGS Water Data collection. Use '
				                  'monitoring-locations, time-series-metadata, latest-continuous, '
				                  'or latest-daily.' )

			return value

		except Exception as e:
			raise

	def coalesce_records( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract dictionary records from a response.

		Purpose:
		    Filter list payloads to dictionaries, select the first list under supported collection
		    keys in dictionary payloads, or wrap a standalone dictionary; return an empty list for
		    other payloads.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted dictionary records.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if payload is None:
				return [ ]

			if isinstance( payload, list ):
				return [ item for item in payload if isinstance( item, dict ) ]

			if not isinstance( payload, dict ):
				return [ ]

			for key in [ 'features', 'items', 'results', 'data', 'value', 'timeSeries',
					'observations' ]:
				value = payload.get( key, None )

				if isinstance( value, list ):
					return [ item for item in value if isinstance( item, dict ) ]

			return [ payload ]

		except Exception as e:
			raise

	def shape_latest_values( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape latest observation records.

		Purpose:
		    Extract location, parameter, statistic, measured value, unit, time, and approval status
		    using alternate provider field names and truthiness-based fallbacks.

		Args:
		    records (List[Dict[str, Any]]): Provider records, optionally containing nested
		        properties and geometry.

		Returns:
		    List[Dict[str, Any]]: Display-oriented latest observation rows.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in records or [ ]:
				properties = item.get( 'properties', { } ) or item

				rows.append( { 'Monitoring Location ID': (
						properties.get( 'monitoring_location_id', None ) or properties.get(
					'monitoringLocationIdentifier', None ) or properties.get( 'site_no', '' )),
						'Name': (
								properties.get( 'monitoring_location_name', None ) or
								properties.get( 'monitoringLocationName', None ) or
								properties.get( 'site_name', '' )),
						'Parameter Code': (
								properties.get( 'parameter_code', None ) or properties.get(
							'parameterCode', '' )),
						'Parameter Name': (
								properties.get( 'parameter_name', None ) or properties.get(
							'parameterName', '' )),
						'Statistic ID': (
								properties.get( 'statistic_id', None ) or properties.get(
							'statisticId', '' )),
						'Value': (
								properties.get( 'result_value', None ) or properties.get( 'value',
							None ) or properties.get( 'primary_value', '' )),
						'Unit': (
								properties.get( 'unit_of_measure', None ) or properties.get(
							'unitOfMeasure', '' )),
						'Time': (
								properties.get( 'time', None ) or properties.get( 'result_time',
							None ) or properties.get( 'resultTime', '' )),
						'Approval Status': (
								properties.get( 'approval_status', None ) or properties.get(
							'approvalStatus', '' )) } )

			return rows

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped water data.

		Purpose:
		    Combine row summaries, retained mode and request metadata, shaped rows, and raw JSON.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
		        rows, and raw provider payload.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url, 'params': state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped water data rows.

		Purpose:
		    Count records and retain the first row's location, parameter, value, and time as
		    strings, using empty strings when missing or falsey.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_location, first_parameter, first_value, and first_time.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_location = ''
			first_parameter = ''
			first_value = ''
			first_time = ''

			if rows:
				first_location = str( rows[ 0 ].get( 'Name', '' ) or rows[
					0 ].get( 'Monitoring Location ID', '' ) or '' )
				first_parameter = str( rows[ 0 ].get( 'Parameter Name', '' ) or '' )
				first_value = str( rows[ 0 ].get( 'Value', '' ) or '' )
				first_time = str(
					rows[ 0 ].get( 'Time', '' ) or rows[ 0 ].get( 'Begin Time', '' ) or '' )

			return { 'count': count, 'first_location': first_location,
					'first_parameter': first_parameter, 'first_value': first_value,
					'first_time': first_time }

		except Exception as e:
			raise

	try:
		throw_if( 'monitoring_location_id', monitoring_location_id )
		throw_if( 'limit', limit )


		state.mode = 'latest-continuous'
		state.monitoring_location_id = monitoring_location_id
		state.parameter_code = validate_parameter_code( parameter_code )
		state.limit = validate_limit( limit )
		throw_if( 'time', time )
		state.timeout = time

		request( collection='latest-continuous', params={
				'monitoring_location_id': state.monitoring_location_id,
				'parameter_code': state.parameter_code,
				'limit': state.limit }, time=state.timeout )

		records = coalesce_records( state.payload )
		rows = shape_latest_values( records )

		return package_response( rows )

	except Exception as e:
		raise
