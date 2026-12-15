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

import csv
import re
import time
import urllib.parse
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

class OpenScience( Fetcher ):
	"""NASA Open Science Data Repository adapter.

	Purpose:
	    Retrieve dataset accession records and metadata, assay, or data queries from the OSDR
	    biodata API. Package JSON or textual responses with their endpoint and query parameters.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    base_url (Optional[str]): Base provider API URL.
	    url (Optional[str]): Latest endpoint or request URL.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    query_text (Optional[str]): Latest query string or encoded query parameters.
	    format_value (Optional[str]): Requested OSDR response format.
	    size (Optional[int]): Reserved result size, initialized to 100; not submitted by
	        retrieval methods.
	    endpoint (Optional[str]): Selected relative OSDR API path.
	    agents (Optional[str]): Configured HTTP user-agent.
	    accession (str): Latest dataset accession identifier.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Any): Latest decoded JSON or text response.
	    result (Optional[Dict[str, Any]]): Latest packaged OSDR response.
	"""
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	query_text: Optional[ str ]
	format_value: Optional[ str ]
	size: Optional[ int ]
	endpoint: Optional[ str ]
	agents: Optional[ str ]
	
	accession: str
	
	def __init__( self ) -> None:
		"""Initialize provider configuration.

		Purpose:
		    Configure the OSDR biodata base URL, user-agent, JSON format default, and empty query
		    and accession state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.base_url = 'https://visualization.osdr.nasa.gov/biodata/api'
		self.url = None
		self.params = { }
		self.query_text = ''
		self.format_value = 'json'
		self.size = 100
		self.endpoint = ''
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		self.accession = ''
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'url', 'params', 'query_text', 'format_value', 'size', 'endpoint',
				'request', 'fetch_dataset', 'fetch_metadata', 'fetch_assays', 'fetch_data', 'fetch',
				'create_schema' ]
	
	def validate_format( self, format_value: str ) -> str:
		"""Validate the requested output format.

		Purpose:
		    Check that the supplied format is one of json, csv, tsv, or browser.

		Args:
		    format_value (str): Response format: json, csv, tsv, or browser.

		Returns:
		    str: Original accepted format string.

		Raises:
		    Error: Raised when the format is missing or unsupported.
		"""
		try:
			throw_if( 'format_value', format_value )
			
			allowed = { 'json', 'csv', 'tsv', 'browser' }
			if format_value not in allowed:
				raise ValueError( "Unsupported format. Use one of: json, csv, tsv, browser." )
			
			return format_value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = 'validate_format( self, format_value: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def coerce_response( self, response: requests.Response ) -> Dict[ str, Any ] | str:
		"""Decode an OSDR HTTP response.

		Purpose:
		    Decode JSON directly for application/json content; otherwise attempt JSON decoding and
		    fall back to response text.

		Args:
		    response (requests.Response): HTTP response to decode.

		Returns:
		    Dict[str, Any] | str: Decoded JSON value or response text; JSON may also have other
		        JSON-compatible types.

		Raises:
		    Error: Raised when response processing fails outside the text fallback.
		"""
		try:
			content_type = str( response.headers.get( 'Content-Type', '' ) ).lower( )
			
			if 'application/json' in content_type:
				return response.json( )
			
			try:
				return response.json( )
			except Exception:
				return response.text
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = 'coerce_response( self, response: requests.Response ) -> Dict[ str, Any ] | str'
			Logger( ).write( exception )
			raise exception
	
	def request( self, time: int=20 ) -> Dict[ str, Any ] | str:
		"""Execute an OSDR request.

		Purpose:
		    Send an HTTP GET using retained URL, parameters and headers, check status, decode the
		    response, and reject JSON objects containing provider errors.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any] | str: Decoded JSON value or response text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'time', time )
			self.timeout = time
			self.response = requests.get( url=self.url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.coerce_response( self.response )
			if isinstance( self.payload, dict ) and self.payload.get( 'error' ):
				raise ValueError( f"NASA OSDR API error: {self.payload[ 'error' ]}" )
			return self.payload
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = 'request( self, time: int=20 ) -> Dict[ str, Any ] | str'
			Logger( ).write( exception )
			raise exception


	def fetch_dataset( self, accession: str, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve a dataset by accession.

		Purpose:
		    Validate the accession identifier, build the dataset endpoint, and package the retrieved
		    data.

		Args:
		    accession (str): Nonblank accession containing letters, digits, underscores, or hyphens.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
		        text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'accession', accession )
			self.accession = accession
			if not re.fullmatch( r'[A-Za-z0-9_-]+', self.accession ):
				raise ValueError( 'Invalid OSDR dataset accession.' )
			self.endpoint = f'/v2/dataset/{self.accession}/'
			self.url = f'{self.base_url}{self.endpoint}'
			self.params = { }
			self.result = { 'mode': 'dataset', 'url': self.url,
				'params': self.params, 'data': self.request( time=time ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = 'fetch_dataset( self, accession: str, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_metadata( self, query: str, format_value: str='json',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve dataset metadata.

		Purpose:
		    Parse the query into parameters, validate and attach the format, and request the
		    metadata endpoint.

		Args:
		    query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
		        parsed into query parameters.
		    format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
		        text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'query', query )
			self.query_text = query
			self.format_value = self.validate_format( format_value )
			self.endpoint = '/v2/query/metadata/'
			self.url = f'{self.base_url}{self.endpoint}'
			self.params = dict( urllib.parse.parse_qsl( self.query_text,
				keep_blank_values=True ) ) if '=' in self.query_text else {
				'query': self.query_text }
			self.params[ 'format' ] = self.format_value
			self.result = { 'mode': 'metadata', 'url': self.url,
				'params': self.params, 'data': self.request( time=time ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = "fetch_metadata( self, query: str, format_value: str='json', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_assays( self, query: str, format_value: str='json',
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve assay information.

		Purpose:
		    Parse the query into parameters, validate and attach the format, and request the assays
		    endpoint.

		Args:
		    query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
		        parsed into query parameters.
		    format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
		        text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'query', query )
			self.query_text = query
			self.format_value = self.validate_format( format_value )
			self.endpoint = '/v2/query/assays/'
			self.url = f'{self.base_url}{self.endpoint}'
			self.params = dict( urllib.parse.parse_qsl( self.query_text,
				keep_blank_values=True ) ) if '=' in self.query_text else {
				'query': self.query_text }
			self.params[ 'format' ] = self.format_value
			self.result = { 'mode': 'assays', 'url': self.url,
				'params': self.params, 'data': self.request( time=time ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = "fetch_assays( self, query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
	
	def fetch_data( self, query: str, format_value: str='json',
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve OSDR data.

		Purpose:
		    Parse the query into parameters, validate and attach the format, and request the data
		    endpoint.

		Args:
		    query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
		        parsed into query parameters.
		    format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
		        text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'query', query )
			self.query_text = query
			self.format_value = self.validate_format( format_value )
			self.endpoint = '/v2/query/data/'
			self.url = f'{self.base_url}{self.endpoint}'
			self.params = dict( urllib.parse.parse_qsl( self.query_text,
				keep_blank_values=True ) ) if '=' in self.query_text else {
				'query': self.query_text }
			self.params[ 'format' ] = self.format_value
			self.result = { 'mode': 'data', 'url': self.url,
				'params': self.params, 'data': self.request( time=time ) }
			return self.result
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = "fetch_data( self, query: str, format_value: str='json', time: int=20 ) -> (Dict[ str, Any ] | None)"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='dataset', query: str='', accession: str='',
			format_value: str='json', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch an OSDR retrieval operation.

		Purpose:
		    Normalize the mode and delegate to dataset, metadata, assays, or data retrieval.

		Args:
		    mode (str): dataset, metadata, assays, or data. Defaults to 'dataset'; blank also
		        selects dataset.
		    query (str): Nonblank query text or URL-encoded key/value pairs; text containing '=' is
		        parsed into query parameters. Defaults to an empty string; required for query modes.
		    accession (str): Dataset accession identifier. Defaults to an empty string; required in
		        dataset mode.
		    format_value (str): Response format: json, csv, tsv, or browser. Defaults to 'json'.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, and response data, which may be decoded JSON or
		        text.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			active_mode = ( mode or 'dataset' ).strip( ).lower( )
			
			if active_mode == 'dataset':
				return self.fetch_dataset( accession=accession, time=time )
			
			if active_mode == 'metadata':
				return self.fetch_metadata( query=query, format_value=format_value, time=time )
			
			if active_mode == 'assays':
				return self.fetch_assays( query=query, format_value=format_value, time=time )
			
			if active_mode == 'data':
				return self.fetch_data( query=query, format_value=format_value, time=time )
			
			raise ValueError( "Unsupported mode. Use one of: dataset, metadata, assays, data." )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = "fetch( self, mode: str='dataset', query: str='', accession: str='', format_value: str = 'json', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str,
			parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None:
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
			
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ), 'description': (f'{description.strip( )} '
			                                                    f'This function uses the '
			                                                    f'{tool.strip( )} service.'),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'OpenScience'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
