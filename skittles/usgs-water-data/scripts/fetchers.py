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

import re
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

class USGSWaterData( Fetcher ):
	"""USGS Water Data OGC API retrieval adapter.

	Purpose:
	    Retrieve monitoring locations, time-series metadata, and latest continuous or daily
	    observations through collection items endpoints, shape records, and package summaries and
	    raw responses.

	Attributes:
	    api_key (Optional[str]): Configured USGS Water Data key, sent in X-API-Key when present.
	    base_url (Optional[str]): OGC API collections base URL.
	    mode (Optional[str]): Selected retrieval operation.
	    collection (Optional[str]): Selected collection identifier.
	    monitoring_location_id (Optional[str]): Monitoring location identifier filter.
	    state_code (Optional[str]): State code filter.
	    county_code (Optional[str]): County code filter.
	    site_type (Optional[str]): Site type filter.
	    parameter_code (Optional[str]): Optional five-digit parameter code filter.
	    limit (Optional[int]): Requested record limit.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    payload (Optional[Any]): Latest decoded JSON object.
	    result (Optional[Dict[str, Any]]): Latest packaged response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	mode: Optional[ str ]
	collection: Optional[ str ]
	monitoring_location_id: Optional[ str ]
	state_code: Optional[ str ]
	county_code: Optional[ str ]
	site_type: Optional[ str ]
	parameter_code: Optional[ str ]
	limit: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured USGS Water Data key, configure the collections endpoint and JSON
		    headers, and initialize monitoring-locations mode, limit of 25, and twenty-second
		    timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.USGS_WATERDATA_API_KEY
		self.base_url = 'https://api.waterdata.usgs.gov/ogcapi/v0/collections'
		self.mode = 'monitoring-locations'
		self.collection = None
		self.monitoring_location_id = ''
		self.state_code = ''
		self.county_code = ''
		self.site_type = ''
		self.parameter_code = ''
		self.limit = 25
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/json', 'User-Agent': self.agents }
		
		if self.api_key:
			self.headers[ 'X-API-Key' ] = self.api_key
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'mode', 'collection', 'monitoring_location_id',
				'state_code', 'county_code', 'site_type', 'parameter_code', 'limit', 'params',
				'payload', 'result', 'response', 'url', 'timeout', 'agents', 'headers',
				'validate_collection', 'validate_limit', 'validate_parameter_code',
				'coalesce_records', 'shape_monitoring_locations', 'shape_time_series_metadata',
				'shape_latest_values', 'summarize_rows', 'package_response', 'request',
				'fetch_monitoring_locations', 'fetch_time_series_metadata',
				'fetch_latest_continuous', 'fetch_latest_daily', 'fetch', 'create_schema' ]
	
	def validate_collection( self, collection: str ) -> str:
		"""Validate an OGC collection identifier.

		Purpose:
		    Accept only the four supported monitoring and observation collection identifiers.

		Args:
		    collection (str): monitoring-locations, time-series-metadata, latest-continuous, or
		        latest-daily.

		Returns:
		    str: Original accepted collection identifier.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'validate_collection( self, collection: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the requested record limit.

		Purpose:
		    Enforce the inclusive range from 1 through 10000.

		Args:
		    limit (int): Requested row limit from 1 through 10000.

		Returns:
		    int: Original accepted record limit.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			

			throw_if( 'limit', limit )

			if limit < 1 or limit > 10000:
				raise ValueError( 'limit must be between 1 and 10000.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_parameter_code( self, parameter_code: str ) -> str:
		"""Validate an optional parameter code.

		Purpose:
		    Accept a blank value or a truthy string matching exactly five digits; return the
		    original value.

		Args:
		    parameter_code (str): Optional five-digit USGS parameter code.

		Returns:
		    str: Original accepted parameter code.

		Raises:
		    Error: Raised when a nonblank code does not match the required format.
		"""
		try:
			value = parameter_code
			
			if value and not re.fullmatch( r'\d{5}', value ):
				raise ValueError( 'parameter_code must be a 5-digit USGS parameter code.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'validate_parameter_code( self, parameter_code: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'coalesce_records( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_monitoring_locations( self,
			records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape monitoring location records.

		Purpose:
		    Read nested properties or the record itself, prefer geometry coordinates, and fall back
		    to alternate provider property names for location metadata.

		Args:
		    records (List[Dict[str, Any]]): Provider records, optionally containing nested
		        properties and geometry.

		Returns:
		    List[Dict[str, Any]]: Location ID, name, site type, state and county codes, latitude,
		        and longitude rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in records or [ ]:
				properties = item.get( 'properties', { } ) or item
				geometry = item.get( 'geometry', { } ) or { }
				coordinates = geometry.get( 'coordinates', [ ] ) or [ ]
				
				longitude = coordinates[ 0 ] if len( coordinates ) > 0 else (
						properties.get( 'longitude', None ) or properties.get( 'dec_long_va',
					None ))
				latitude = coordinates[ 1 ] if len( coordinates ) > 1 else (
						properties.get( 'latitude', None ) or properties.get( 'dec_lat_va', None ))
				
				rows.append( { 'Monitoring Location ID': (
						properties.get( 'monitoring_location_id', None ) or properties.get(
					'monitoringLocationIdentifier', None ) or properties.get( 'site_no', '' )),
						'Name': (
								properties.get( 'monitoring_location_name', None ) or
								properties.get( 'monitoringLocationName', None ) or
								properties.get( 'station_nm', '' )),
						'Site Type': (
								properties.get( 'site_type', None ) or properties.get( 'siteType',
							None ) or properties.get( 'site_tp_cd', '' )),
						'State Code': (
								properties.get( 'state_code', None ) or properties.get(
							'stateCode', None ) or properties.get( 'state_cd', '' )),
						'County Code': (
								properties.get( 'county_code', None ) or properties.get(
							'countyCode', None ) or properties.get( 'county_cd', '' )),
						'Latitude': latitude, 'Longitude': longitude } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'shape_monitoring_locations( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_time_series_metadata( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
		"""Shape time-series metadata records.

		Purpose:
		    Extract location, parameter, statistic, unit, and time bounds using alternate provider
		    field names.

		Args:
		    records (List[Dict[str, Any]]): Provider records, optionally containing nested
		        properties and geometry.

		Returns:
		    List[Dict[str, Any]]: Location identifiers and names, parameter codes and names,
		        statistic IDs, units, and begin/end times.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
						'Unit': (
								properties.get( 'unit_of_measure', None ) or properties.get(
							'unitOfMeasure', '' )),
						'Begin Time': (
								properties.get( 'begin_time', None ) or properties.get(
							'beginTime', '' )),
						'End Time': (
								properties.get( 'end_time', None ) or properties.get( 'endTime',
							'' )) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'shape_time_series_metadata( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_latest_values( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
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
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'shape_latest_values( self, records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped water data rows.

		Purpose:
		    Count records and retain the first row's location, parameter, value, and time as
		    strings, using empty strings when missing or falsey.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_location, first_parameter, first_value, and first_time.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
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
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Package shaped water data.

		Purpose:
		    Combine row summaries, retained mode and request metadata, shaped rows, and raw JSON.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
		        rows, and raw provider payload.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, collection: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None):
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'collection', collection )
			throw_if( 'params', params )

			
			if not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			self.collection = self.validate_collection( collection )
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/{self.collection}/items'
			self.params = { }
			
			
			for key, value in params.items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			if self.api_key:
				self.headers[ 'X-API-Key' ] = self.api_key
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'USGS Water Data response must be a JSON object.' )
			if self.payload.get( 'error' ) or self.payload.get( 'type' ) == 'https://www.opengis.net/def/exceptions/ogcapi-features-1/1.0':
				raise ValueError( str( self.payload.get( 'detail', self.payload.get( 'error', 'USGS Water Data API request failed.' ) ) ) )
			if isinstance( self.payload.get( 'status' ), int ) and self.payload[ 'status' ] >= 400:
				raise ValueError( 'USGS Water Data API returned an error status.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = 'request( self, collection: str, params: Dict[ str, Any ], time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_monitoring_locations( self, monitoring_location_id: str='', state_code: str='',
			county_code: str='', site_type: str='', limit: int=25,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve monitoring locations.

		Purpose:
		    Request the monitoring-locations collection using optional geographic and site filters,
		    extract records, and shape location metadata.

		Args:
		    monitoring_location_id (str): Optional monitoring location identifier. Defaults to an
		        empty string.
		    state_code (str): Optional state code. Defaults to an empty string.
		    county_code (str): Optional county code. Defaults to an empty string.
		    site_type (str): Optional site type. Defaults to an empty string.
		    limit (int): Requested row limit from 1 through 10000. Defaults to 25.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
		        rows, and raw provider payload.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'limit', limit )

			
			self.mode = 'monitoring-locations'
			self.monitoring_location_id = monitoring_location_id
			self.state_code = state_code
			self.county_code = county_code
			self.site_type = site_type
			self.limit = self.validate_limit( limit )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( collection='monitoring-locations', params={
					'monitoring_location_id': self.monitoring_location_id,
					'state_code': self.state_code, 'county_code': self.county_code,
					'site_type': self.site_type, 'limit': self.limit }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_monitoring_locations( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = "fetch_monitoring_locations( self, monitoring_location_id: str='', state_code: str='', county_code: str='', site_type: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_time_series_metadata( self, monitoring_location_id: str='', parameter_code: str = '',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve time-series metadata.

		Purpose:
		    Request the time-series-metadata collection using a required monitoring location
		    identifier, optional parameter code and validated limit, then shape time-series metadata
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'monitoring_location_id', monitoring_location_id )
			throw_if( 'limit', limit )

			
			self.mode = 'time-series-metadata'
			self.monitoring_location_id = monitoring_location_id
			self.parameter_code = self.validate_parameter_code( parameter_code )
			self.limit = self.validate_limit( limit )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( collection='time-series-metadata', params={
					'monitoring_location_id': self.monitoring_location_id,
					'parameter_code': self.parameter_code,
					'limit': self.limit }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_time_series_metadata( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = "fetch_time_series_metadata( self, monitoring_location_id: str='', parameter_code: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_latest_continuous( self, monitoring_location_id: str='', parameter_code: str='',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'monitoring_location_id', monitoring_location_id )
			throw_if( 'limit', limit )

			
			self.mode = 'latest-continuous'
			self.monitoring_location_id = monitoring_location_id
			self.parameter_code = self.validate_parameter_code( parameter_code )
			self.limit = self.validate_limit( limit )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( collection='latest-continuous', params={
					'monitoring_location_id': self.monitoring_location_id,
					'parameter_code': self.parameter_code,
					'limit': self.limit }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_latest_values( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = "fetch_latest_continuous( self, monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_latest_daily( self, monitoring_location_id: str='', parameter_code: str='',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve latest daily observations.

		Purpose:
		    Request the latest-daily collection using a required monitoring location identifier,
		    optional parameter code and validated limit, then shape latest observation records.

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
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'monitoring_location_id', monitoring_location_id )
			throw_if( 'limit', limit )

			
			self.mode = 'latest-daily'
			self.monitoring_location_id = monitoring_location_id
			self.parameter_code = self.validate_parameter_code( parameter_code )
			self.limit = self.validate_limit( limit )
			throw_if( 'time', time )
			self.timeout = time
			
			self.request( collection='latest-daily', params={
					'monitoring_location_id': self.monitoring_location_id,
					'parameter_code': self.parameter_code,
					'limit': self.limit }, time=self.timeout )
			
			records = self.coalesce_records( self.payload )
			rows = self.shape_latest_values( records )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = "fetch_latest_daily( self, monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='monitoring-locations', monitoring_location_id: str='',
			state_code: str='', county_code: str='', site_type: str='', parameter_code: str = '',
			limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a USGS Water Data retrieval operation.

		Purpose:
		    Select a supported collection and forward the applicable location, geographic,
		    parameter, and pagination filters.

		Args:
		    mode (str): monitoring-locations, time-series-metadata, latest-continuous, or
		        latest-daily. Defaults to 'monitoring-locations'.
		    monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
		        string; required for time-series metadata and latest-value modes.
		    state_code (str): Optional state code. Defaults to an empty string.
		    county_code (str): Optional county code. Defaults to an empty string.
		    site_type (str): Optional site type. Defaults to an empty string.
		    parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
		        string.
		    limit (int): Requested row limit from 1 through 10000. Defaults to 25.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
		        rows, and raw provider payload.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'monitoring-locations':
				return self.fetch_monitoring_locations(
					monitoring_location_id=monitoring_location_id, state_code=state_code,
					county_code=county_code, site_type=site_type, limit=limit, time=time )
			
			if self.mode == 'time-series-metadata':
				return self.fetch_time_series_metadata(
					monitoring_location_id=monitoring_location_id, parameter_code=parameter_code,
					limit=limit, time=time )
			
			if self.mode == 'latest-continuous':
				return self.fetch_latest_continuous(
					monitoring_location_id=monitoring_location_id, parameter_code=parameter_code,
					limit=limit, time=time )
			
			if self.mode == 'latest-daily':
				return self.fetch_latest_daily( monitoring_location_id=monitoring_location_id,
					parameter_code=parameter_code, limit=limit, time=time )
			
			raise ValueError( 'Unsupported USGS Water Data mode. Use monitoring-locations, '
			                  'time-series-metadata, latest-continuous, or latest-daily.' )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'USGSWaterData'
			exception.method = "fetch( self, mode: str='monitoring-locations', monitoring_location_id: str='', state_code: str='', county_code: str='', site_type: str='', parameter_code: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'USGSWaterData'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
