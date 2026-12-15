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

class Wonder( Fetcher ):
	"""CDC WONDER XML request adapter.

	Purpose:
	    Build local XML request templates for CDC WONDER datasets and submit caller-supplied XML
	    as form data to the configured datarequest endpoint.

	Attributes:
	    base_url (Optional[str]): CDC WONDER datarequest endpoint base URL.
	    mode (Optional[str]): Selected retrieval operation.
	    dataset_id (Optional[str]): Selected CDC WONDER database identifier.
	    request_xml (Optional[str]): Generated template or submitted XML request string.
	    params (Optional[Dict[str, Any]]): Latest template metadata or submitted form parameters.
	    payload (Optional[Any]): Generated template metadata or raw XML response dictionary.
	    result (Optional[Dict[str, Any]]): Latest packaged response.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	"""
	base_url: Optional[ str ]
	mode: Optional[ str ]
	dataset_id: Optional[ str ]
	request_xml: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	result: Optional[ Dict[ str, Any ] ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Configure the CDC WONDER datarequest URL, D76 dataset default, metadata_template mode,
		    form-encoded request headers, and a twenty-second timeout.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://wonder.cdc.gov/controller/datarequest'
		self.mode = 'metadata_template'
		self.dataset_id = 'D76'
		self.request_xml = ''
		self.params = { }
		self.payload = { }
		self.result = { }
		self.response = None
		self.url = None
		self.timeout = 20
		self.agents = cfg.AGENTS
		self.headers = { 'Accept': 'application/xml, text/xml, text/plain',
				'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': self.agents, }
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'mode', 'dataset_id', 'request_xml', 'params', 'payload', 'result',
				'response', 'url', 'timeout', 'agents', 'headers', 'normalize_dataset_id',
				'build_template', 'fetch_template', 'submit_query', 'fetch', 'create_schema' ]
	
	def normalize_dataset_id( self, dataset_id: str ) -> str:
		"""Validate a CDC WONDER dataset identifier.

		Purpose:
		    Require uppercase D followed by one to four digits; preserve the accepted identifier.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits.

		Returns:
		    str: Original accepted dataset identifier.

		Raises:
		    Error: Raised when the supplied value is missing, invalid, or outside the accepted
		        constraints.
		"""
		try:
			throw_if( 'dataset_id', dataset_id )
			
			value = dataset_id
			
			if not re.fullmatch( r'D\d{1,4}', value ):
				raise ValueError( 'CDC WONDER Dataset ID must use the format D followed by '
				                  'digits, '
				                  'such as D76.' )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Wonder'
			exception.method = 'normalize_dataset_id( self, dataset_id: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def build_template( self, dataset_id: str='D76' ) -> str:
		"""Build a local XML request template.

		Purpose:
		    Validate the dataset identifier and construct XML containing data-use acceptance, B_1,
		    M_1, and totals parameters. No network request is issued.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits. Defaults to 'D76'.

		Returns:
		    str: Generated XML request template.

		Raises:
		    Error: Raised when dataset validation or template construction fails.
		"""
		try:
			self.dataset_id = self.normalize_dataset_id( dataset_id )
			self.request_xml = (f'<request>\n'
			                    f'  <request-parameters>\n'
			                    f'    <parameter>\n'
			                    f'      <name>accept_datause_restrictions</name>\n'
			                    f'      <value>true</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>B_1</name>\n'
			                    f'      <value>{self.dataset_id}.V1</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>M_1</name>\n'
			                    f'      <value>{self.dataset_id}.M1</value>\n'
			                    f'    </parameter>\n'
			                    f'    <parameter>\n'
			                    f'      <name>O_show_totals</name>\n'
			                    f'      <value>true</value>\n'
			                    f'    </parameter>\n'
			                    f'  </request-parameters>\n'
			                    f'</request>')
			
			return self.request_xml
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Wonder'
			exception.method = "build_template( self, dataset_id: str='D76' ) -> str"
			Logger( ).write( exception )
			raise exception
	
	def fetch_template( self, dataset_id: str='D76' ) -> Dict[ str, Any ] | None:
		"""Package a local CDC WONDER request template.

		Purpose:
		    Build the dataset URL, generate the XML template, and package it with notes about POST
		    submission. No metadata is retrieved from the provider.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits. Defaults to 'D76'.

		Returns:
		    Dict[str, Any]: Template mode, endpoint URL, dataset identifier, generated XML, and
		        submission notes.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'metadata_template'
			self.dataset_id = self.normalize_dataset_id( dataset_id )
			self.url = f'{self.base_url}/{self.dataset_id}'
			self.params = { 'dataset_id': self.dataset_id }
			self.payload = { 'dataset_id': self.dataset_id,
					'request_xml': self.build_template( dataset_id=self.dataset_id ),
					'notes': ('CDC WONDER expects POST requests to '
					          'https://wonder.cdc.gov/controller/datarequest/[database ID] '
					          'with a request_xml parameter and acceptance of data-use '
					          'restrictions.'), }
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
					'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Wonder'
			exception.method = "fetch_template( self, dataset_id: str='D76' ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def submit_query( self, dataset_id: str, request_xml: str,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Submit a CDC WONDER XML query.

		Purpose:
		    Validate the dataset and nonblank XML, POST form data with acceptance of data-use
		    restrictions set to true, and retain the raw response text without parsing XML.

		Args:
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits.
		    request_xml (str): Nonblank XML request body supplied by the caller.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Query mode, endpoint URL, dataset identifier and acceptance indicator,
		        and raw response text under data.xml.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'request_xml', request_xml )

			
			self.mode = 'query_xml'
			self.dataset_id = self.normalize_dataset_id( dataset_id )
			self.request_xml = request_xml
			throw_if( 'time', time )
			self.timeout = time
			self.url = f'{self.base_url}/{self.dataset_id}'
			self.params = { 'request_xml': self.request_xml,
					'accept_datause_restrictions': 'true', }
			
			
			self.response = requests.post( url=self.url, data=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			
			self.payload = { 'xml': self.response.text, }
			self.result = { 'mode': self.mode, 'url': self.url,
					'params': { 'dataset_id': self.dataset_id,
							'accept_datause_restrictions': 'true', }, 'data': self.payload, }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Wonder'
			exception.method = 'submit_query( self, dataset_id: str, request_xml: str, time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='metadata_template', dataset_id: str='D76', request_xml: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a CDC WONDER operation.

		Purpose:
		    Select local template generation or XML query submission; timeout applies only to query
		    submission.

		Args:
		    mode (str): metadata_template or query_xml. Defaults to 'metadata_template'.
		    dataset_id (str): CDC WONDER identifier matching uppercase D followed by one to four
		        digits. Defaults to 'D76'.
		    request_xml (str): Nonblank XML request body supplied by the caller. Defaults to an
		        empty string; required in query_xml mode.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Local template metadata or submitted query response.

		Raises:
		    Error: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			
			self.mode = mode
			
			if self.mode == 'metadata_template':
				return self.fetch_template( dataset_id=dataset_id )
			
			if self.mode == 'query_xml':
				return self.submit_query( dataset_id=dataset_id, request_xml=request_xml,
					time=time )
			
			raise ValueError( "Unsupported CDC WONDER mode. Use 'metadata_template' or "
			                  "'query_xml'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Wonder'
			exception.method = "fetch( self, mode: str='metadata_template', dataset_id: str='D76', request_xml: str = '', time: int=20 ) -> Dict[ str, Any ] | None"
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
			exception.cause = 'Wonder'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
