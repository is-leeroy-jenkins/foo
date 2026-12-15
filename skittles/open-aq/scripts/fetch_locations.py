"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_locations.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_locations.py' company='Terry D. Eppler'>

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
    fetch_locations.py — OpenAQ skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import math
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

def fetch_locations( country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str='', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://api.openaq.org/v3'
	state.api_key = os.getenv( 'OPENAQ_API_KEY' )
	state.mode = 'locations'
	state.endpoint = ''
	state.location_id = None
	state.parameter_id = None
	state.country_id = None
	state.coordinates = ''
	state.radius = 25000
	state.providers_id = ''
	state.parameters_id = ''
	state.limit = 25
	state.page = 1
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

	def validate_positive_integer( name: str, value: Any, maximum: int | None=None ) -> ( int):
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_coordinates( coordinates: str='' ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def validate_radius( radius: int ) -> int:
		"""Validate the geographic search radius.

		Purpose:
		    Delegate positive integer validation with maximum 100000.

		Args:
		    radius (int): Integer search radius from 1 through 100000; booleans are rejected.

		Returns:
		    int: Original accepted radius.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			value = validate_positive_integer( name='radius', value=radius, maximum=100000 )

			return value

		except Exception as e:
			raise

	def request( endpoint: str, params: Optional[ Dict[ str, Any ] ]=None, time: int=20 ) -> Dict[ str, Any ] | None:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			state.endpoint = endpoint.strip( ).strip( '/' )
			state.endpoint = validate_endpoint( state.endpoint )

			if params is not None and not isinstance( params, dict ):
				raise ValueError( 'params must be a dictionary.' )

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

			state.headers[ 'X-API-Key' ] = state.api_key
			state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
				timeout=state.timeout )
			state.response.raise_for_status( )
			state.payload = state.response.json( )
			if not isinstance( state.payload, dict ) or state.payload.get( 'error' ) or state.payload.get( 'errors' ):
				raise ValueError( 'OpenAQ returned an invalid or error response.' )
			if not isinstance( state.payload.get( 'results' ), list ) or any( not isinstance( item, dict ) for item in state.payload[ 'results' ] ):
				raise ValueError( 'OpenAQ results must be an array of objects.' )
			state.result = { 'url': state.url, 'params': state.params, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def validate_endpoint( endpoint: str ) -> str:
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
		    Exception: Raised when the supplied value fails validation.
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
			raise

	def shape_location_rows( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Shape monitoring location records.

		Purpose:
		    Extract location identifiers, names, locality, timezone, country, provider or owner,
		    parameter metadata, coordinates and date bounds.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Display-oriented monitoring location rows.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			rows: List[ Dict[ str, Any ] ] = [ ]

			for item in coalesce_results( payload ):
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
			raise

	def coalesce_results( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract OpenAQ result objects.

		Purpose:
		    Filter a list payload or a dictionary's results list to dictionaries; return an empty
		    list for other input.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted result dictionaries.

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

			results = payload.get( 'results', [ ] )

			if isinstance( results, list ):
				return [ item for item in results if isinstance( item, dict ) ]

			return [ ]

		except Exception as e:
			raise

	def package_response( rows: List[ Dict[ str, Any ] ], params: Optional[ Dict[ str, Any ] ]=None ) -> Dict[ str, Any ]:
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
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			state.result = { 'mode': state.mode, 'url': state.url,
					'params': params if params is not None else state.params,
					'summary': summarize_rows( rows ), 'rows': rows, 'raw': state.payload }

			return state.result

		except Exception as e:
			raise

	def summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
		"""Summarize shaped OpenAQ records.

		Purpose:
		    Count rows and extract first-row resource, parameter and country labels using alternate
		    display fields.

		Args:
		    rows (List[Dict[str, Any]]): Shaped row dictionaries.

		Returns:
		    Dict[str, Any]: Count, first_result, first_parameter, and first_country.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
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
			raise

	try:
		state.mode = 'locations'
		state.country_id = (
				None if country_id is None else validate_positive_integer( 'country_id',
					country_id ))
		state.coordinates = validate_coordinates( coordinates )
		state.radius = validate_radius( radius )
		state.providers_id = ( providers_id or '' ).strip( )
		state.parameters_id = ( parameters_id or '' ).strip( )
		state.limit = validate_positive_integer( 'limit', limit, maximum=1000 )
		state.page = validate_positive_integer( 'page', page )

		throw_if( 'time', time )
		state.timeout = time

		request( endpoint='locations', params={ 'country_id': state.country_id,
				'coordinates': state.coordinates, 'radius': state.radius,
				'providers_id': state.providers_id, 'parameters_id': state.parameters_id,
				'limit': state.limit, 'page': state.page }, time=state.timeout )

		rows = shape_location_rows( state.payload )

		return package_response( rows )

	except Exception as e:
		raise
