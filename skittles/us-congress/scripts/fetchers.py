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

class Congress( Fetcher ):
	"""Congress.gov legislative data adapter.

	Purpose:
	    Retrieve Congress records, bills, laws, and committee reports through the Congress.gov v3
	    API, with pagination, type filters, and individual record identifiers.

	Attributes:
	    api_key (Optional[str]): Congress.gov API key loaded from configuration.
	    base_url (Optional[str]): Base provider API URL.
	    url (Optional[str]): Latest endpoint URL or client operation identifier.
	    params (Optional[Dict[str, Any]]): Latest request parameters, including the API key.
	    payload (Optional[Dict[str, Any]]): Latest decoded provider response.
	    result (Optional[Dict[str, Any]]): Latest packaged response.
	    mode (Optional[str]): Selected retrieval operation.
	    congress_number (Optional[int]): Selected Congress number.
	    bill_type (Optional[str]): Selected bill or resolution type.
	    bill_number (Optional[int]): Selected bill or resolution number.
	    law_type (Optional[str]): Selected public or private law type.
	    law_number (Optional[int]): Selected law number.
	    report_type (Optional[str]): Selected committee report type.
	    report_number (Optional[int]): Selected committee report number.
	    offset (Optional[int]): Requested nonnegative pagination offset.
	    limit (Optional[int]): Requested page size.
	    sort (Optional[str]): Provider sort expression.
	    from_date_time (Optional[str]): Lower bill update-date-time filter.
	    to_date_time (Optional[str]): Upper bill update-date-time filter.
	    conference (Optional[bool]): Conference-report filter.
	    response (Optional[Response]): Latest HTTP response.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    agents (Optional[str]): Configured HTTP user-agent.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	"""
	api_key: Optional[ str ]
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Dict[ str, Any ] ]
	result: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	congress_number: Optional[ int ]
	bill_type: Optional[ str ]
	bill_number: Optional[ int ]
	law_type: Optional[ str ]
	law_number: Optional[ int ]
	report_type: Optional[ str ]
	report_number: Optional[ int ]
	offset: Optional[ int ]
	limit: Optional[ int ]
	sort: Optional[ str ]
	from_date_time: Optional[ str ]
	to_date_time: Optional[ str ]
	conference: Optional[ bool ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Load the configured Congress.gov API key and user-agent; initialize the v3 endpoint,
		    JSON headers, congresses mode, and pagination and sorting defaults.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.CONGRESS_API_KEY
		self.base_url = 'https://api.congress.gov/v3'
		self.url = None
		self.params = { }
		self.payload = { }
		self.result = { }
		self.mode = 'congresses'
		self.congress_number = None
		self.bill_type = ''
		self.bill_number = None
		self.law_type = ''
		self.law_number = None
		self.report_type = ''
		self.report_number = None
		self.offset = 0
		self.limit = 20
		self.sort = 'updateDate+desc'
		self.from_date_time = ''
		self.to_date_time = ''
		self.conference = False
		self.response = None
		self.headers = { 'Accept': 'application/json', 'User-Agent': cfg.AGENTS }
		self.agents = cfg.AGENTS
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'api_key', 'base_url', 'url', 'params', 'payload', 'result', 'mode',
				'congress_number', 'bill_type', 'bill_number', 'law_type', 'law_number',
				'report_type', 'report_number', 'offset', 'limit', 'sort', 'from_date_time',
				'to_date_time', 'conference', 'response', 'headers', 'agents', 'validate_limit',
				'validate_offset', 'normalize_bill_type', 'normalize_law_type',
				'normalize_report_type', 'build_params', 'request', 'fetch_congresses',
				'fetch_bills', 'fetch_bill', 'fetch_laws', 'fetch_law', 'fetch_reports',
				'fetch_report', 'fetch', 'create_schema' ]
	
	def validate_limit( self, limit: int ) -> int:
		"""Validate the requested record limit.

		Purpose:
		    Enforce the inclusive range from 1 through 250.

		Args:
		    limit (int): Requested record limit from 1 through 250.

		Returns:
		    int: Original accepted limit.

		Raises:
		    Error: Raised when the limit is missing or outside the range.
		"""
		try:
			

			throw_if( 'limit', limit )

			if limit < 1 or limit > 250:
				raise ValueError( 'limit must be between 1 and 250.' )
			
			return limit
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'validate_limit( self, limit: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def validate_offset( self, offset: int ) -> int:
		"""Validate the pagination offset.

		Purpose:
		    Reject missing or negative offsets.

		Args:
		    offset (int): Nonnegative result offset.

		Returns:
		    int: Original accepted offset.

		Raises:
		    Error: Raised when the offset is missing or negative.
		"""
		try:
			

			throw_if( 'offset', offset )

			if offset < 0:
				raise ValueError( 'offset must be greater than or equal to 0.' )
			
			return offset
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'validate_offset( self, offset: int ) -> int'
			Logger( ).write( exception )
			raise exception
	
	def normalize_bill_type( self, bill_type: str ) -> str:
		"""Validate a bill type.

		Purpose:
		    Accept only supported lowercase bill and resolution type codes without changing their
		    values.

		Args:
		    bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.

		Returns:
		    str: Original accepted bill type.

		Raises:
		    Error: Raised when the type is missing or unsupported.
		"""
		try:
			throw_if( 'bill_type', bill_type )
			value = bill_type
			allowed = { 'hr', 's', 'hjres', 'sjres', 'hconres', 'sconres', 'hres', 'sres' }
			if value not in allowed:
				raise ValueError( "Unsupported bill_type. Use 'hr', 's', 'hjres', 'sjres', "
				                  "'hconres', 'sconres', 'hres', or 'sres'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'normalize_bill_type( self, bill_type: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def normalize_law_type( self, law_type: str ) -> str:
		"""Validate a law type.

		Purpose:
		    Accept only pub or priv without changing the supplied value.

		Args:
		    law_type (str): Law type: pub or priv.

		Returns:
		    str: Original accepted law type.

		Raises:
		    Error: Raised when the type is missing or unsupported.
		"""
		try:
			throw_if( 'law_type', law_type )
			value = law_type
			
			allowed = { 'pub', 'priv' }
			
			if value not in allowed:
				raise ValueError( "Unsupported law_type. Use 'pub' or 'priv'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'normalize_law_type( self, law_type: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def normalize_report_type( self, report_type: str ) -> str:
		"""Validate a committee report type.

		Purpose:
		    Accept only hrpt, srpt, or erpt without changing the supplied value.

		Args:
		    report_type (str): Report type: hrpt, srpt, or erpt.

		Returns:
		    str: Original accepted report type.

		Raises:
		    Error: Raised when the type is missing or unsupported.
		"""
		try:
			throw_if( 'report_type', report_type )
			value = report_type
			
			allowed = { 'hrpt', 'srpt', 'erpt' }
			
			if value not in allowed:
				raise ValueError( "Unsupported report_type. Use 'hrpt', 'srpt', or 'erpt'." )
			
			return value
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'normalize_report_type( self, report_type: str ) -> str'
			Logger( ).write( exception )
			raise exception
	
	def build_params( self, limit: int=20, offset: int=0,
			sort: str='updateDate+desc' ) -> Dict[ str, Any ]:
		"""Construct common list-request parameters.

		Purpose:
		    Validate and retain paging and sorting values, then return the API key, JSON format,
		    limit, offset, and sort parameters.

		Args:
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    sort (str): Nonblank provider sort expression. Defaults to 'updateDate+desc'.

		Returns:
		    Dict[str, Any]: Common request parameters, including the API key.

		Raises:
		    Error: Raised when pagination or sort validation fails.
		"""
		try:
			
			self.limit = self.validate_limit( limit )
			self.offset = self.validate_offset( offset )
			throw_if( 'sort', sort )
			self.sort = sort
			
			return { 'api_key': self.api_key, 'format': 'json', 'limit': self.limit,
					'offset': self.offset, 'sort': self.sort }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = "build_params( self, limit: int=20, offset: int=0, sort: str='updateDate+desc' ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception
	
	def request( self, mode: str, url: str, params: Dict[ str, Any ],
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Execute a Congress.gov request.

		Purpose:
		    Retain the operation, URL, timeout and parameters; send a GET request, check HTTP
		    status, and package the decoded JSON response.

		Args:
		    mode (str): Nonblank operation label.
		    url (str): Nonblank endpoint URL.
		    params (Dict[str, Any]): Nonempty request parameter dictionary.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			throw_if( 'url', url )
			throw_if( 'params', params )

			
			self.mode = mode
			self.url = url
			throw_if( 'time', time )
			self.timeout = time
			self.params = params
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': { key: value for key, value in self.params.items( ) if key != 'api_key' },
					'data': self.payload }
			
			return self.result
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'request( self, mode: str, url: str, params: Dict[ str, Any ], time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_congresses( self, limit: int=20, offset: int=0,
			time: int=20 ) -> (Dict[ str, Any ] | None):
		"""Retrieve Congress records.

		Purpose:
		    Build the us-congress endpoint with common list parameters and descending update-date
		    sorting.

		Args:
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			self.url = f'{self.base_url}/us-congress'
			self.params = self.build_params( limit=limit, offset=offset, sort='updateDate+desc' )
			
			return self.request( mode='congresses', url=self.url, params=self.params, time=time )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'fetch_congresses( self, limit: int=20, offset: int=0, time: int=20 ) -> (Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_bills( self, congress: int, bill_type: str='', offset: int=0, limit: int=20,
			sort: str='updateDate+desc', from_date_time: str='', to_date_time: str='',
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve bills for a Congress.

		Purpose:
		    Build the Congress-specific bill endpoint, optionally restrict bill type, and attach
		    paging, sort, and nonblank update-date-time filters.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
		        Defaults to an empty string for all types.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    sort (str): Nonblank provider sort expression. Defaults to 'updateDate+desc'.
		    from_date_time (str): Optional lower update-date-time filter passed to the provider.
		        Defaults to an empty string.
		    to_date_time (str): Optional upper update-date-time filter passed to the provider.
		        Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'us-congress', congress )
			
			self.congress_number = congress
			self.bill_type = bill_type
			self.from_date_time = from_date_time
			self.to_date_time = to_date_time
			
			if self.bill_type:
				self.bill_type = self.normalize_bill_type( self.bill_type )
				self.url = f'{self.base_url}/bill/{self.congress_number}/{self.bill_type}'
			else:
				self.url = f'{self.base_url}/bill/{self.congress_number}'
			
			self.params = self.build_params( limit=limit, offset=offset, sort=sort )
			
			if self.from_date_time:
				self.params[ 'fromDateTime' ] = self.from_date_time
			
			if self.to_date_time:
				self.params[ 'toDateTime' ] = self.to_date_time
			
			return self.request( mode='bills', url=self.url, params=self.params, time=time )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = "fetch_bills( self, us-congress: int, bill_type: str='', offset: int=0, limit: int=20, sort: str='updateDate+desc', from_date_time: str='', to_date_time: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_bill( self, congress: int, bill_type: str, bill_number: int,
			time: int=20 ) -> ( Dict[ str, Any ] | None):
		"""Retrieve an individual bill.

		Purpose:
		    Validate the bill type and construct the endpoint for the supplied Congress and bill
		    number.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
		    bill_number (int): Bill or resolution number.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'us-congress', congress )
			throw_if( 'bill_type', bill_type )
			throw_if( 'bill_number', bill_number )
			
			self.congress_number = congress
			self.bill_type = self.normalize_bill_type( bill_type )
			self.bill_number = bill_number
			self.url = (f'{self.base_url}/bill/{self.congress_number}/'
			            f'{self.bill_type}/{self.bill_number}')
			self.params = { 'api_key': self.api_key, 'format': 'json' }
			
			return self.request( mode='bill_detail', url=self.url, params=self.params, time=time )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'fetch_bill( self, us-congress: int, bill_type: str, bill_number: int, time: int=20 ) -> ( Dict[ str, Any ] | None)'
			Logger( ).write( exception )
			raise exception
	
	def fetch_laws( self, congress: int, law_type: str='', offset: int=0,
			limit: int=20, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve laws for a Congress.

		Purpose:
		    Build the law collection endpoint, optionally restrict law type, and attach common list
		    parameters.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    law_type (str): Law type: pub or priv. Defaults to an empty string for all types.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'us-congress', congress )
			
			self.congress_number = congress
			self.law_type = law_type
			
			if self.law_type:
				self.law_type = self.normalize_law_type( self.law_type )
				self.url = f'{self.base_url}/law/{self.congress_number}/{self.law_type}'
			else:
				self.url = f'{self.base_url}/law/{self.congress_number}'
			
			self.params = self.build_params( limit=limit, offset=offset, sort='updateDate+desc' )
			
			return self.request( mode='laws', url=self.url, params=self.params, time=time )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = "fetch_laws( self, us-congress: int, law_type: str='', offset: int=0, limit: int=20, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_law( self, congress: int, law_type: str, law_number: int,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve an individual law.

		Purpose:
		    Validate the law type and construct the endpoint for the supplied Congress and law
		    number.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    law_type (str): Law type: pub or priv.
		    law_number (int): Law number.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'us-congress', congress )
			throw_if( 'law_type', law_type )
			throw_if( 'law_number', law_number )
			
			self.congress_number = congress
			self.law_type = self.normalize_law_type( law_type )
			self.law_number = law_number
			self.url = (f'{self.base_url}/law/{self.congress_number}/'
			            f'{self.law_type}/{self.law_number}')
			self.params = { 'api_key': self.api_key, 'format': 'json' }
			
			return self.request( mode='law_detail', url=self.url, params=self.params, time=time )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'fetch_law( self, us-congress: int, law_type: str, law_number: int, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_reports( self, congress: int, report_type: str='', offset: int=0,
			limit: int=20, conference: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve committee reports for a Congress.

		Purpose:
		    Build the committee-report collection endpoint, optionally restrict report type, and
		    attach paging and conference filters.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    report_type (str): Report type: hrpt, srpt, or erpt. Defaults to an empty string for all
		        types.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    conference (bool): Conference-report filter. Defaults to False.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'conference', conference )

			throw_if( 'us-congress', congress )
			
			self.congress_number = congress
			self.report_type = report_type
			self.conference = conference
			
			if self.report_type:
				self.report_type = self.normalize_report_type( self.report_type )
				self.url = (f'{self.base_url}/committee-report/'
				            f'{self.congress_number}/{self.report_type}')
			else:
				self.url = f'{self.base_url}/committee-report/{self.congress_number}'
			
			self.params = self.build_params( limit=limit, offset=offset, sort='updateDate+desc' )
			self.params[ 'conference' ] = str( self.conference ).lower( )
			
			return self.request( mode='reports', url=self.url, params=self.params, time=time )
		
		except Error:
			raise
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = "fetch_reports( self, us-congress: int, report_type: str='', offset: int=0, limit: int = 20, conference: bool=False, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch_report( self, congress: int, report_type: str, report_number: int,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve an individual committee report.

		Purpose:
		    Validate report type and construct the endpoint for the supplied Congress and report
		    number.

		Args:
		    congress (int): Congress number used in the endpoint path.
		    report_type (str): Report type: hrpt, srpt, or erpt.
		    report_number (int): Committee report number.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'us-congress', congress )
			throw_if( 'report_type', report_type )
			throw_if( 'report_number', report_number )
			
			self.congress_number = congress
			self.report_type = self.normalize_report_type( report_type )
			self.report_number = report_number
			self.url = (f'{self.base_url}/committee-report/{self.congress_number}/'
			            f'{self.report_type}/{self.report_number}')
			self.params = { 'api_key': self.api_key, 'format': 'json' }
			
			return self.request( mode='report_detail', url=self.url, params=self.params,
				time=time )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'fetch_report( self, us-congress: int, report_type: str, report_number: int, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='congresses', congress: int=0, bill_type: str='',
			bill_number: int=0, law_type: str='', law_number: int=0, report_type: str='',
			report_number: int=0, offset: int=0, limit: int=20, sort: str='updateDate+desc',
			from_date_time: str='', to_date_time: str='', conference: bool=False,
			time: int=20 ) -> Dict[ str, Any ] | None:
		"""Dispatch a legislative retrieval operation.

		Purpose:
		    Select the requested list or individual-record method and forward its applicable
		    identifiers and filters.

		Args:
		    mode (str): congresses, bills, bill_detail, laws, law_detail, reports, or report_detail.
		        Defaults to 'congresses'.
		    congress (int): Congress number used in the endpoint path. Defaults to 0; supply a valid
		        Congress for legislative record modes.
		    bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
		        Defaults to an empty string.
		    bill_number (int): Individual bill number. Defaults to 0.
		    law_type (str): Law type: pub or priv. Defaults to an empty string.
		    law_number (int): Individual law number. Defaults to 0.
		    report_type (str): Report type: hrpt, srpt, or erpt. Defaults to an empty string.
		    report_number (int): Individual report number. Defaults to 0.
		    offset (int): Nonnegative result offset. Defaults to 0.
		    limit (int): Requested record count from 1 through 250. Defaults to 20.
		    sort (str): Nonblank provider sort expression. Defaults to 'updateDate+desc'.
		    from_date_time (str): Optional lower update-date-time filter passed to the provider.
		        Defaults to an empty string.
		    to_date_time (str): Optional upper update-date-time filter passed to the provider.
		        Defaults to an empty string.
		    conference (bool): Conference-report filter. Defaults to False.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, endpoint URL, submitted parameters (including the API key), and
		        decoded provider data.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			
			if self.mode == 'congresses':
				return self.fetch_congresses( limit=limit, offset=offset, time=time )
			
			if self.mode == 'bills':
				return self.fetch_bills( congress=congress, bill_type=bill_type, offset=offset,
					limit=limit, sort=sort, from_date_time=from_date_time,
					to_date_time=to_date_time, time=time )
			
			if self.mode == 'bill_detail':
				return self.fetch_bill( congress=congress, bill_type=bill_type,
					bill_number=bill_number, time=time )
			
			if self.mode == 'laws':
				return self.fetch_laws( congress=congress, law_type=law_type, offset=offset,
					limit=limit, time=time )
			
			if self.mode == 'law_detail':
				return self.fetch_law( congress=congress, law_type=law_type,
					law_number=law_number, time=time )
			
			if self.mode == 'reports':
				return self.fetch_reports( congress=congress, report_type=report_type,
					offset=offset, limit=limit, conference=conference, time=time )
			
			if self.mode == 'report_detail':
				return self.fetch_report( congress=congress, report_type=report_type,
					report_number=report_number, time=time )
			
			raise ValueError( "Unsupported Congress mode. Use 'congresses', 'bills', "
			                  "'bill_detail', 'laws', 'law_detail', 'reports', "
			                  "or 'report_detail'." )
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = "fetch( self, mode: str='congresses', us-congress: int=0, bill_type: str='', bill_number: int=0, law_type: str='', law_number: int=0, report_type: str='', report_number: int=0, offset: int=0, limit: int=20, sort: str = 'updateDate+desc', from_date_time: str='', to_date_time: str='', conference: bool = False, time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def create_schema( self, function: str, tool: str, description: str, parameters: dict,
			required: list[ str ] ) -> Dict[ str, str ] | None:
		"""Build a function schema.

		Purpose:
		    Construct a JSON-compatible function description with object parameter definitions and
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
			
			return { 'name': function.strip( ),
					'description': (f"{description.strip( )} This function uses the "
					                f"{tool.strip( )} service."),
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'Congress'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
