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

import math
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

class OpenAQ( Fetcher ):
	"""OpenAQ v3 air-quality retrieval adapter.

	Purpose:
	    Retrieve country, provider, parameter, location, and latest-measurement resources through
	    OpenAQ v3, validate geographic and pagination arguments, and package shaped records.

	Attributes:
	    base_url (Optional[str]): Base provider API URL.
	    api_key (Optional[str]): Provider credential loaded from configuration; sent in
	        X-API-Key.
	    mode (Optional[str]): Selected retrieval operation.
	    endpoint (Optional[str]): Selected relative API endpoint.
	    location_id (Optional[int]): Selected location identifier.
	    parameter_id (Optional[int]): Selected measurement parameter identifier.
	    country_id (Optional[int]): Optional country identifier filter.
	    coordinates (Optional[str]): Normalized latitude,longitude selection.
	    radius (Optional[int]): Requested integer search radius.
	    providers_id (Optional[str]): Optional provider identifier filter text.
	    parameters_id (Optional[str]): Optional parameter identifier filter text.
	    limit (Optional[int]): Requested page size.
	    page (Optional[int]): Requested one-based page number.
	    params (Optional[Dict[str, Any]]): Latest request parameters or descriptive request
	        metadata.
	    payload (Optional[Any]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged provider response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	api_key: Optional[ str ]
	mode: Optional[ str ]
	endpoint: Optional[ str ]
	location_id: Optional[ int ]
	parameter_id: Optional[ int ]
	country_id: Optional[ int ]
	coordinates: Optional[ str ]
	radius: Optional[ int ]
	providers_id: Optional[ str ]
	parameters_id: Optional[ str ]
	limit: Optional[ int ]
	page: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured OpenAQ key, configure v3 endpoint and JSON headers, initialize
		    locations mode, radius of 25000, page size of 25, page one, and twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://api.openaq.org/v3'
		self.api_key = cfg.OPENAQ_API_KEY
		self.mode = 'locations'
		self.endpoint = ''
		self.location_id = None
		self.parameter_id = None
		self.country_id = None
		self.coordinates = ''
		self.radius = 25000
		self.providers_id = ''
		self.parameters_id = ''
		self.limit = 25
		self.page = 1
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
		return [ 'base_url', 'api_key', 'mode', 'endpoint', 'location_id', 'parameter_id',
				'country_id', 'coordinates', 'radius', 'providers_id', 'parameters_id', 'limit',
				'page', 'params', 'payload', 'result', 'response', 'url', 'timeout', 'agents',
				'headers', 'validate_mode', 'validate_endpoint',
				'validate_positive_integer', 'validate_non_negative_integer',
				'validate_coordinates', 'validate_radius', 'coalesce_results',
				'shape_resource_rows', 'shape_location_rows', 'shape_latest_rows',
				'summarize_rows',
				'package_response', 'request', 'fetch_countries', 'fetch_providers',
				'fetch_parameters', 'fetch_parameter_latest', 'fetch_locations', 'fetch_latest',
				'fetch', 'create_schema' ]
	
	def validate_mode( self, mode: str ) -> str:
		"""Validate an OpenAQ retrieval mode.

		Purpose:
		    Trim and lowercase the mode and accept only supported operations.

		Args:
		    mode (str): countries, providers, parameters, parameter_latest, locations, or latest;
		        trimmed and lowercased.

		Returns:
		    str: Normalized accepted mode.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'mode', mode )
			
			value = mode.strip( ).lower( )
			allowed = { 'countries', 'providers', 'parameters', 'parameter_latest', 'locations',
					'latest' }
			
			if value not in allowed:
				raise ValueError( 'Unsupported OpenAQ mode. Use countries, providers, parameters, '
				                  'parameter_latest, locations, or latest.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'validate_mode( self, mode: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_endpoint( self, endpoint: str ) -> str:
		"""Validate an OpenAQ relative endpoint.

		Purpose:
		    Trim whitespace and surrounding slashes, reject full URLs and parent-directory markers,
		    and require a supported resource path.

		Args:
		    endpoint (str): Relative path countries, providers, parameters, locations,
		        parameters/{id}/latest, or locations/{id}/latest; IDs contain digits.

		Returns:
		    str: Normalized accepted endpoint.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			
			value = endpoint.strip( ).strip( '/' )
			
			if value.startswith( 'http://' ) or value.startswith( 'https://' ):
				raise ValueError( 'endpoint must be a path segment, not a full URL.' )
			
			if '..' in value:
				raise ValueError( 'endpoint cannot contain parent-directory markers.' )
			
			if not re.fullmatch( r'(countries|providers|parameters|locations|'
			                     r'parameters/\d+/latest|locations/\d+/latest)', value ):
				raise ValueError( 'Unsupported OpenAQ endpoint path.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'validate_endpoint( self, endpoint: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def validate_positive_integer( self, name: str, value: Any,
			maximum: int | None=None ) -> ( int):
		"""Validate a positive integer.

		Purpose:
		    Require a positive integer excluding booleans and enforce an optional validated positive
		    integer maximum.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Positive integer to validate.
		    maximum (int | None): Optional positive integer upper bound. Defaults to None.

		Returns:
		    int: Original accepted integer.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )

			
			throw_if( name, value )

			if maximum is not None:
				throw_if( 'maximum', maximum )
				if type( maximum ) is not int or maximum < 1:
					raise ValueError( 'maximum must be a positive integer.' )

			
			if type( value ) is not int or value < 1:
				raise ValueError( f'{name} must be greater than or equal to 1.' )
			
			if maximum is not None and value > maximum:
				raise ValueError( f'{name} must be less than or equal to {maximum}.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'validate_positive_integer( self, name: str, value: Any, maximum: int | None = None ) -> ( int)'
			Logger( ).write( exception )
			raise exception
	
	def validate_non_negative_integer( self, name: str, value: Any ) -> int:
		"""Validate a nonnegative integer.

		Purpose:
		    Require an integer at least zero, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Nonnegative integer to validate.

		Returns:
		    int: Original accepted integer.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )
			
			throw_if( name, value )
			
			number = value
			
			if type( number ) is not int or number < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )
			
			return number
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'validate_non_negative_integer( self, name: str, value: Any ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_coordinates( self, coordinates: str='' ) -> str:
		"""Validate and serialize a coordinate pair.

		Purpose:
		    Allow blank or parse two finite numeric coordinates, validate geographic ranges, and
		    serialize latitude then longitude.

		Args:
		    coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
		        from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
		        empty string.

		Returns:
		    str: Comma-separated floating-point coordinates or an empty string.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			value = ( coordinates or '' ).strip( )
			
			if not value:
				return ''
			
			parts = [ part.strip( ) for part in value.split( ',' ) ]
			
			if len( parts ) != 2:
				raise ValueError( 'coordinates must use latitude,longitude format.' )
			
			latitude = float( parts[ 0 ] )
			longitude = float( parts[ 1 ] )
			if not math.isfinite( latitude ) or not math.isfinite( longitude ):
				raise ValueError( 'coordinates must contain finite values.' )
			
			if latitude < -90.0 or latitude > 90.0:
				raise ValueError( 'coordinates latitude must be between -90 and 90.' )
			
			if longitude < -180.0 or longitude > 180.0:
				raise ValueError( 'coordinates longitude must be between -180 and 180.' )
			
			return f'{latitude},{longitude}'
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = "validate_coordinates( self, coordinates: str='' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def validate_radius( self, radius: int ) -> int:
		"""Validate the geographic search radius.

		Purpose:
		    Delegate positive integer validation with maximum 100000.

		Args:
		    radius (int): Integer search radius from 1 through 100000; booleans are rejected.

		Returns:
		    int: Original accepted radius.

		Raises:
		    Error: Raised when the supplied value fails validation.
		"""
		try:
			value = self.validate_positive_integer( name='radius', value=radius, maximum=100000 )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'validate_radius( self, radius: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def coalesce_results( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract OpenAQ result objects.

		Purpose:
		    Filter a list payload or a dictionary's results list to dictionaries; return an empty
		    list for other input.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted result dictionaries.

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
			
			results = payload.get( 'results', [ ] )
			
			if isinstance( results, list ):
				return [ item for item in results if isinstance( item, dict ) ]
			
			return [ ]
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'coalesce_results( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_resource_rows( self, payload: Any, resource_name: str ) -> List[ Dict[ str, Any ] ]:
		"""Shape OpenAQ resource metadata.

		Purpose:
		    Extract identifier, name, display name, code, resource label and date bounds; include
		    parameter count and first parameter for nonempty parameter lists.

		Args:
		    payload (Any): Decoded provider response.
		    resource_name (str): Nonblank resource label.

		Returns:
		    List[Dict[str, Any]]: Display-oriented resource metadata rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'resource_name', resource_name )
			
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in self.coalesce_results( payload ):
				row = { 'Id': item.get( 'id', '' ), 'Name': item.get( 'name', '' ),
						'Display Name': (
								item.get( 'displayName', None ) or item.get( 'display_name',
							None ) or item.get( 'name', '' )),
						'Code': item.get( 'code', '' ), 'Resource': resource_name,
						'First Datetime': item.get( 'datetimeFirst', '' ),
						'Last Datetime': item.get( 'datetimeLast', '' ) }
				
				parameters = item.get( 'parameters', [ ] )
				if isinstance( parameters, list ) and parameters:
					row[ 'Parameter Count' ] = len( parameters )
					row[ 'First Parameter' ] = (parameters[ 0 ].get( 'name', '' ) if isinstance(
						parameters[ 0 ], dict ) else '')
				
				rows.append( row )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'shape_resource_rows( self, payload: Any, resource_name: str ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_location_rows( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Shape monitoring location records.

		Purpose:
		    Extract location identifiers, names, locality, timezone, country, provider or owner,
		    parameter metadata, coordinates and date bounds.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Display-oriented monitoring location rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in self.coalesce_results( payload ):
				coordinates = item.get( 'coordinates', { } ) or { }
				country = item.get( 'country', { } ) or { }
				provider = item.get( 'provider', { } ) or item.get( 'owner', { } ) or { }
				parameters = item.get( 'parameters', [ ] ) or [ ]
				
				latitude = (
						coordinates.get( 'latitude', None ) if isinstance( coordinates, dict )
						else None)
				longitude = (
						coordinates.get( 'longitude', None ) if isinstance( coordinates,
							dict ) else None)
				
				rows.append( { 'Location Id': item.get( 'id', '' ), 'Name': item.get( 'name', '' ),
						'Locality': item.get( 'locality', '' ),
						'Timezone': item.get( 'timezone', '' ), 'Country': (
								country.get( 'name', '' ) if isinstance( country, dict ) else
								country),
						'Country Code': (
								country.get( 'code', '' ) if isinstance( country, dict ) else ''),
						'Provider': (
								provider.get( 'name', '' ) if isinstance( provider, dict ) else
								provider),
						'Parameter Count': (
								len( parameters ) if isinstance( parameters, list ) else 0),
						'First Parameter': (parameters[
							0 ].get( 'name', '' ) if isinstance( parameters, list ) and parameters
						                             and isinstance(
							parameters[ 0 ], dict ) else ''), 'Latitude': latitude,
						'Longitude': longitude, 'First Datetime': item.get( 'datetimeFirst', '' ),
						'Last Datetime': item.get( 'datetimeLast', '' ) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'shape_location_rows( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def shape_latest_rows( self, payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Shape latest measurement records.

		Purpose:
		    Extract location and sensor identifiers, parameter metadata, measured value, unit, UTC
		    datetime or supplied date value, period label, and coordinates.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Display-oriented latest measurement rows.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]
			
			for item in self.coalesce_results( payload ):
				location = item.get( 'location', { } ) or { }
				parameter = item.get( 'parameter', { } ) or { }
				coordinates = item.get( 'coordinates', { } ) or { }
				period = item.get( 'period', { } ) or { }
				datetime_value = item.get( 'datetime', { } ) or item.get( 'date', { } ) or { }
				
				rows.append( { 'Location Id': (
						location.get( 'id', item.get( 'locationsId', '' ) ) if isinstance( location, dict ) else item.get( 'locationsId', '' )),
					'Sensor Id': item.get( 'sensorsId', '' ),
						'Name': (
						location.get( 'name', '' ) if isinstance( location, dict ) else ''),
						'Parameter': (
								parameter.get( 'name', '' ) if isinstance( parameter, dict ) else
								item.get( 'parameter', '' )),
						'Parameter Id': (
								parameter.get( 'id', '' ) if isinstance( parameter, dict ) else
								''),
						'Value': item.get( 'value', '' ), 'Unit': (
						item.get( 'unit', '' ) or (parameter.get( 'units', '' ) if isinstance( parameter, dict ) else '')),
						'Datetime': (
								datetime_value.get( 'utc', '' ) if isinstance( datetime_value,
									dict ) else datetime_value),
						'Period Label': (
								period.get( 'label', '' ) if isinstance( period, dict ) else ''),
						'Latitude': (
								coordinates.get( 'latitude', None ) if isinstance( coordinates,
									dict ) else None),
						'Longitude': (
								coordinates.get( 'longitude', None ) if isinstance( coordinates,
									dict ) else None) } )
			
			return rows
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'shape_latest_rows( self, payload: Any ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped OpenAQ records.

		Purpose:
		    Count rows and extract first-row resource, parameter and country labels using alternate
		    display fields.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_result, first_parameter, and first_country.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			count = len( rows or [ ] )
			first_result = ''
			first_parameter = ''
			first_country = ''
			
			if rows:
				first_result = str(
					rows[ 0 ].get( 'Name', '' ) or rows[ 0 ].get( 'Display Name', '' ) or rows[
						0 ].get( 'Location Id', '' ) or rows[ 0 ].get( 'Id', '' ) or '' )
				first_parameter = str( rows[ 0 ].get( 'First Parameter', '' ) or rows[
					0 ].get( 'Parameter', '' ) or '' )
				first_country = str(
					rows[ 0 ].get( 'Country', '' ) or rows[ 0 ].get( 'Country Code', '' ) or '' )
			
			return { 'count': count, 'first_result': first_result,
					'first_parameter': first_parameter, 'first_country': first_country }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'summarize_rows( self, rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def package_response( self, rows: List[ Dict[ str, Any ] ],
			params: Optional[ Dict[ str, Any ] ]=None ) -> Dict[ str, Any ]:
		"""Package shaped OpenAQ records.

		Purpose:
		    Combine mode, URL, explicit parameter metadata or retained parameters, summary, shaped
		    rows, and raw provider response.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.result = { 'mode': self.mode, 'url': self.url,
					'params': params if params is not None else self.params,
					'summary': self.summarize_rows( rows ), 'rows': rows, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'package_response( self, rows: List[ Dict[ str, Any ] ], params: Optional[ Dict[ str, Any ] ] = None ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute an OpenAQ v3 request.

		Purpose:
		    Validate endpoint, optional dictionary and timeout, omit None and blank strings, set
		    X-API-Key, issue a GET, and require a successful JSON object containing a results list
		    of dictionaries.

		Args:
		    endpoint (str): Relative path countries, providers, parameters, locations,
		        parameters/{id}/latest, or locations/{id}/latest; IDs contain digits.
		    params (Dict[str, Any] | None): Optional query parameter dictionary. Defaults to None.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Endpoint URL, request parameters, and raw decoded response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			self.endpoint = endpoint.strip( ).strip( '/' )
			self.endpoint = self.validate_endpoint( self.endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )
			
			throw_if( 'time', time )
			if type( time ) is not int or time < 1:
				raise ValueError( 'time must be a positive integer.' )
			self.timeout = time
			self.url = f'{self.base_url}/{self.endpoint}'
			self.params = { }
			
			
			for key, value in (params or { }).items( ):
				if value is None:
					continue
				
				if isinstance( value, str ) and not value.strip( ):
					continue
				
				self.params[ key ] = value
			
			self.headers[ 'X-API-Key' ] = self.api_key
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ) or self.payload.get( 'error' ) or self.payload.get( 'errors' ):
				raise ValueError( 'OpenAQ returned an invalid or error response.' )
			if not isinstance( self.payload.get( 'results' ), list ) or any( not isinstance( item, dict ) for item in self.payload[ 'results' ] ):
				raise ValueError( 'OpenAQ results must be an array of objects.' )
			self.result = { 'url': self.url, 'params': self.params, 'raw': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'request( self, endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_countries( self, providers_id: str='', parameters_id: str='',
			limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve OpenAQ country resources.

		Purpose:
		    Validate pagination, attach optional provider and parameter filters, request countries
		    and shape resource metadata.

		Args:
		    providers_id (str): Optional provider identifier filter text. Defaults to an empty
		        string.
		    parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
		        string.
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        100.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'countries'
			self.providers_id = ( providers_id or '' ).strip( )
			self.parameters_id = ( parameters_id or '' ).strip( )
			self.limit = self.validate_positive_integer( 'limit', limit, maximum=1000 )
			self.page = self.validate_positive_integer( 'page', page )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='countries', params={ 'providers_id': self.providers_id,
					'parameters_id': self.parameters_id, 'limit': self.limit,
					'page': self.page }, time=self.timeout )
			
			rows = self.shape_resource_rows( self.payload, 'countries' )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = "fetch_countries( self, providers_id: str='', parameters_id: str='', limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_providers( self, limit: int=100, page: int=1,
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve OpenAQ providers.

		Purpose:
		    Validate page size and page number, request the providers endpoint, and shape resource
		    metadata.

		Args:
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        100.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'providers'
			self.limit = self.validate_positive_integer( 'limit', limit, maximum=1000 )
			self.page = self.validate_positive_integer( 'page', page )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='providers', params={ 'limit': self.limit,
					'page': self.page }, time=self.timeout )
			
			rows = self.shape_resource_rows( self.payload, 'providers' )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'fetch_providers( self, limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_parameters( self, limit: int=100, page: int=1,
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve OpenAQ parameters.

		Purpose:
		    Validate page size and page number, request the parameters endpoint, and shape resource
		    metadata.

		Args:
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        100.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'parameters'
			self.limit = self.validate_positive_integer( 'limit', limit, maximum=1000 )
			self.page = self.validate_positive_integer( 'page', page )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='parameters', params={ 'limit': self.limit,
					'page': self.page }, time=self.timeout )
			
			rows = self.shape_resource_rows( self.payload, 'parameters' )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'fetch_parameters( self, limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_parameter_latest( self, parameter_id: int, limit: int=100, page: int=1,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve latest measurements by parameter.

		Purpose:
		    Validate parameter identifier and pagination, request its latest endpoint, shape
		    measurement records, and retain descriptive parameter metadata.

		Args:
		    parameter_id (int): Positive integer parameter identifier.
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        100.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'parameter_latest'
			self.parameter_id = self.validate_positive_integer( name='parameter_id',
				value=parameter_id )
			self.limit = self.validate_positive_integer( 'limit', limit, maximum=1000 )
			self.page = self.validate_positive_integer( 'page', page )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint=f'parameters/{self.parameter_id}/latest', params={
					'limit': self.limit, 'page': self.page }, time=self.timeout )
			
			rows = self.shape_latest_rows( self.payload )
			
			return self.package_response( rows=rows, params={ 'parameter_id': self.parameter_id,
					'limit': self.limit, 'page': self.page } )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'fetch_parameter_latest( self, parameter_id: int, limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_locations( self, country_id: int=None, coordinates: str='', radius: int=25000,
			providers_id: str='', parameters_id: str='', limit: int=25, page: int=1,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve OpenAQ monitoring locations.

		Purpose:
		    Validate optional country identifier, coordinate pair, radius and pagination, attach
		    optional provider and parameter filters, and shape location results. Radius is submitted
		    even when coordinates are omitted.

		Args:
		    country_id (int | None): Optional positive integer country identifier. Defaults to None.
		    coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
		        from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
		        empty string.
		    radius (int): Integer search radius from 1 through 100000; booleans are rejected.
		        Defaults to 25000.
		    providers_id (str): Optional provider identifier filter text. Defaults to an empty
		        string.
		    parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
		        string.
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        25.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'locations'
			self.country_id = (
					None if country_id is None else self.validate_positive_integer( 'country_id',
						country_id ))
			self.coordinates = self.validate_coordinates( coordinates )
			self.radius = self.validate_radius( radius )
			self.providers_id = ( providers_id or '' ).strip( )
			self.parameters_id = ( parameters_id or '' ).strip( )
			self.limit = self.validate_positive_integer( 'limit', limit, maximum=1000 )
			self.page = self.validate_positive_integer( 'page', page )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint='locations', params={ 'country_id': self.country_id,
					'coordinates': self.coordinates, 'radius': self.radius,
					'providers_id': self.providers_id, 'parameters_id': self.parameters_id,
					'limit': self.limit, 'page': self.page }, time=self.timeout )
			
			rows = self.shape_location_rows( self.payload )
			
			return self.package_response( rows )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = "fetch_locations( self, country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str='', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_latest( self, location_id: int, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve latest measurements by location.

		Purpose:
		    Validate the location identifier, request its latest endpoint without pagination
		    arguments, and shape measurement records.

		Args:
		    location_id (int): Positive integer location identifier.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'latest'
			self.location_id = self.validate_positive_integer( name='location_id',
				value=location_id )

			throw_if( 'time', time )
			self.timeout = time
			
			self.request( endpoint=f'locations/{self.location_id}/latest', params={ },
				time=self.timeout )
			
			rows = self.shape_latest_rows( self.payload )
			
			return self.package_response( rows=rows, params={ 'location_id': self.location_id } )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = 'fetch_latest( self, location_id: int, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='locations', location_id: int=None, parameter_id: int=None,
			country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str = '',
			parameters_id: str='', limit: int=25, page: int=1,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an OpenAQ retrieval operation.

		Purpose:
		    Validate mode and forward applicable resource, location, parameter, geographic and
		    pagination arguments.

		Args:
		    mode (str): countries, providers, parameters, parameter_latest, locations, or latest;
		        trimmed and lowercased. Defaults to 'locations'.
		    location_id (int | None): Positive integer location identifier. Defaults to None;
		        required in latest mode.
		    parameter_id (int | None): Positive integer parameter identifier. Defaults to None;
		        required in parameter_latest mode.
		    country_id (int | None): Optional positive integer country identifier. Defaults to None.
		    coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
		        from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
		        empty string.
		    radius (int): Integer search radius from 1 through 100000; booleans are rejected.
		        Defaults to 25000.
		    providers_id (str): Optional provider identifier filter text. Defaults to an empty
		        string.
		    parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
		        string.
		    limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
		        25.
		    page (int): Positive integer page number; booleans are rejected. Defaults to 1.
		    time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
		        20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
		        provider data.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = self.validate_mode( mode )
			
			if self.mode == 'countries':
				return self.fetch_countries( providers_id=providers_id,
					parameters_id=parameters_id, limit=limit, page=page, time=time )
			
			if self.mode == 'providers':
				return self.fetch_providers( limit=limit, page=page, time=time )
			
			if self.mode == 'parameters':
				return self.fetch_parameters( limit=limit, page=page, time=time )
			
			if self.mode == 'parameter_latest':
				return self.fetch_parameter_latest( parameter_id=parameter_id, limit=limit,
					page=page, time=time )
			
			if self.mode == 'locations':
				return self.fetch_locations( country_id=country_id, coordinates=coordinates,
					radius=radius, providers_id=providers_id, parameters_id=parameters_id,
					limit=limit, page=page, time=time )
			
			if self.mode == 'latest':
				return self.fetch_latest( location_id=location_id, time=time )
			
			raise ValueError( 'Unsupported OpenAQ mode. Use countries, providers, parameters, '
			                  'parameter_latest, locations, or latest.' )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenAQ'
			exception.method = "fetch( self, mode: str='locations', location_id: int=None, parameter_id: int=None, country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str = '', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None"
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
		    parameters (dict): Nonempty parameter-property dictionary.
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
			exception.cause = 'OpenAQ'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
