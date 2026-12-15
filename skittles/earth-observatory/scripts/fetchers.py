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

class EarthObservatory( Fetcher ):
	"""NASA EONET event and reference-data adapter.

	Purpose:
	    Retrieve natural events, categories, sources, and imagery-layer metadata through the NASA
	    EONET v3 API, packaging the selected collection with request metadata.

	Attributes:
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    base_url (Optional[str]): Base provider API URL.
	    url (Optional[str]): Latest endpoint or request URL.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Any): Latest decoded EONET JSON object.
	    result (Optional[Dict[str, Any]]): Latest packaged event or reference collection.
	    params (Optional[Dict[str, Any]]): Latest request parameters.
	    mode (Optional[str]): Selected retrieval operation.
	    status (Optional[str]): Requested event status.
	    category (Optional[str]): Event or imagery-layer category filter.
	    source (Optional[str]): Event source filter.
	    days (Optional[int]): Event lookback period in days.
	    limit (Optional[int]): Requested record count.
	    start_date (Optional[str]): Start date of the requested interval.
	    end_date (Optional[str]): End date of the requested interval.
	    agents (Optional[str]): Configured HTTP user-agent.
	"""
	base_url: Optional[ str ]
	url: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	mode: Optional[ str ]
	status: Optional[ str ]
	category: Optional[ str ]
	source: Optional[ str ]
	days: Optional[ int ]
	limit: Optional[ int ]
	start_date: Optional[ str ]
	end_date: Optional[ str ]
	agents: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize provider configuration.

		Purpose:
		    Configure the EONET v3 base URL, user-agent, twenty-second timeout, and open-event
		    defaults without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.headers = { }
		self.base_url = 'https://eonet.gsfc.nasa.gov/api/v3'
		self.url = None
		self.timeout = 20
		self.response = None
		self.payload = { }
		self.result = { }
		self.params = { }
		self.mode = 'events'
		self.status = 'open'
		self.category = ''
		self.source = ''
		self.days = 30
		self.limit = 20
		self.start_date = ''
		self.end_date = ''
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'url', 'params', 'mode', 'status', 'category', 'source', 'days',
				'limit', 'start_date', 'end_date', 'request', 'fetch_events', 'fetch_categories',
				'fetch_sources', 'fetch_layers', 'fetch', 'create_schema' ]
	
	def request( self, time: int=20 ) -> Dict[ str, Any ]:
		"""Execute the configured endpoint request.

		Purpose:
		    Send an HTTP GET using the retained URL, parameters, and headers, check HTTP status,
		    decode JSON, and reject provider error responses.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Decoded provider JSON object.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:

			throw_if( 'time', time )
			self.timeout = time
			self.response = requests.get( url=self.url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			if not isinstance( self.payload, dict ):
				raise ValueError( 'NASA EONET response must be a JSON object.' )
			if self.payload.get( 'error' ):
				raise ValueError( f"NASA EONET error: {self.payload[ 'error' ]}" )
			return self.payload
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = 'request( self, time: int=20 ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception
	
	def fetch_events( self, status: str='open', category: str='', source: str='',
			limit: int=20, days: int=30, start_date: str='',
			end_date: str='', time: int=20 ) -> Dict[ str, Any ]:
		"""Retrieve natural events.

		Purpose:
		    Validate status, positive limits and paired dates; request events using an explicit date
		    range when present, otherwise use the lookback period.

		Args:
		    status (str): Event status: open, closed, or all. Defaults to 'open'.
		    category (str): Optional category filter. Defaults to an empty string.
		    source (str): Optional source filter. Defaults to an empty string.
		    limit (int): Positive requested event count. Defaults to 20.
		    days (int): Positive lookback in days when no explicit dates are supplied. Defaults to
		        30.
		    start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
		        empty string.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
		        empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, events collection, title, and description.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'status', status )
			throw_if( 'limit', limit )
			throw_if( 'days', days )
			self.mode = 'events'
			self.status = status
			self.category = category
			self.source = source
			self.limit = limit
			self.days = days
			self.start_date = start_date
			self.end_date = end_date
			if self.status not in ( 'open', 'closed', 'all' ):
				raise ValueError( 'status must be open, closed, or all.' )
			if self.limit < 1 or self.days < 1:
				raise ValueError( 'limit and days must be positive integers.' )
			if ( self.start_date != '' ) != ( self.end_date != '' ):
				raise ValueError( 'start_date and end_date must be supplied together.' )
			if self.start_date:
				start = dt.datetime.strptime( self.start_date, '%Y-%m-%d' ).date( )
				end = dt.datetime.strptime( self.end_date, '%Y-%m-%d' ).date( )
				if start > end:
					raise ValueError( 'start_date must be on or before end_date.' )
			self.url = f'{self.base_url}/events'
			self.params = { 'status': self.status, 'limit': self.limit }
			if self.category:
				self.params[ 'category' ] = self.category
			if self.source:
				self.params[ 'source' ] = self.source
			if self.start_date:
				self.params[ 'start' ] = self.start_date
				self.params[ 'end' ] = self.end_date
			else:
				self.params[ 'days' ] = self.days
			self.payload = self.request( time=time )
			if not isinstance( self.payload.get( 'events', [ ] ), list ):
				raise ValueError( 'NASA EONET events must be a list.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'events': self.payload.get( 'events', [ ] ),
				'title': self.payload.get( 'title', '' ),
				'description': self.payload.get( 'description', '' ) }
			return self.result

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = "fetch_events( self, **args ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception
	
	def fetch_categories( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve event categories.

		Purpose:
		    Request the categories endpoint and validate that the returned category collection is a
		    list.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, categories collection, title, and description.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'categories'
			self.url = f'{self.base_url}/categories'
			self.params = { }
			self.payload = self.request( time=time )
			if not isinstance( self.payload.get( 'categories', [ ] ), list ):
				raise ValueError( 'NASA EONET categories must be a list.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'categories': self.payload.get( 'categories', [ ] ),
				'title': self.payload.get( 'title', '' ),
				'description': self.payload.get( 'description', '' ) }
			return self.result

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = 'fetch_categories( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_sources( self, time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve event sources.

		Purpose:
		    Request the sources endpoint and validate that the returned source collection is a list.

		Args:
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, sources collection, title, and description.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'sources'
			self.url = f'{self.base_url}/sources'
			self.params = { }
			self.payload = self.request( time=time )
			if not isinstance( self.payload.get( 'sources', [ ] ), list ):
				raise ValueError( 'NASA EONET sources must be a list.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'sources': self.payload.get( 'sources', [ ] ),
				'title': self.payload.get( 'title', '' ),
				'description': self.payload.get( 'description', '' ) }
			return self.result

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = 'fetch_sources( self, time: int=20 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def fetch_layers( self, category: str='', time: int=20 ) -> Dict[ str, Any ] | None:
		"""Retrieve imagery-layer metadata.

		Purpose:
		    Optionally validate a category identifier, request the layers endpoint, and flatten
		    nested category layer lists or use the top-level layers list.

		Args:
		    category (str): Optional category identifier containing letters, digits, underscores, or
		        hyphens. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Mode, URL, parameters, category, flattened layer list, title, and
		        description.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			self.mode = 'layers'
			self.category = category
			if self.category and not re.fullmatch( r'[A-Za-z0-9_-]+', self.category ):
				raise ValueError( 'category must be a valid EONET category identifier.' )
			self.url = f'{self.base_url}/layers'
			if self.category:
				self.url = f'{self.url}/{self.category}'
			self.params = { }
			self.payload = self.request( time=time )
			categories = self.payload.get( 'categories', [ ] )
			if not isinstance( categories, list ):
				raise ValueError( 'NASA EONET layer categories must be a list.' )
			layers = [ ]
			for item in categories:
				if not isinstance( item, dict ) or not isinstance( item.get( 'layers', [ ] ), list ):
					raise ValueError( 'NASA EONET layer category is malformed.' )
				layers.extend( item.get( 'layers', [ ] ) )
			if not categories:
				layers = self.payload.get( 'layers', [ ] )
			if not isinstance( layers, list ):
				raise ValueError( 'NASA EONET layers must be a list.' )
			self.result = { 'mode': self.mode, 'url': self.url, 'params': self.params,
				'category': self.category, 'layers': layers,
				'title': self.payload.get( 'title', '' ),
				'description': self.payload.get( 'description', '' ) }
			return self.result

		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = "fetch_layers( self, category: str='', time: int=20 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='events', status: str='open', category: str='', source: str='',
			limit: int=20, days: int=30, start_date: str='', end_date: str='',
			time: int=20 ) ->  Dict[ str, Any ]:
		"""Dispatch an EONET operation.

		Purpose:
		    Select the events, categories, sources, or layers retrieval method and pass the
		    applicable arguments.

		Args:
		    mode (str): events, categories, sources, or layers. Defaults to 'events'.
		    status (str): Event status: open, closed, or all. Defaults to 'open'.
		    category (str): Optional category filter. Defaults to an empty string.
		    source (str): Optional source filter. Defaults to an empty string.
		    limit (int): Positive requested event count. Defaults to 20.
		    days (int): Positive lookback in days when no explicit dates are supplied. Defaults to
		        30.
		    start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
		        empty string.
		    end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
		        empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Packaged collection and metadata for the selected operation.

		Raises:
		    Error: Raised when input validation, retrieval, or response processing fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode

			throw_if( 'time', time )
			self.timeout = time
			if self.mode == 'events':
				self.status = status
				self.category = category
				self.source = source
				self.limit = limit
				self.days = days
				self.start_date = start_date
				self.end_date = end_date
				return self.fetch_events( status=self.status, category=self.category,
					source=self.source, limit=self.limit, days=self.days,
					start_date=self.start_date, end_date=self.end_date, time=self.timeout )
			if self.mode == 'categories':
				return self.fetch_categories( time=self.timeout )
			if self.mode == 'sources':
				return self.fetch_sources( time=self.timeout )
			if self.mode == 'layers':
				self.category = category
				return self.fetch_layers( category=self.category, time=self.timeout )
			raise ValueError( "Use 'events', 'categories', 'sources', or 'layers'." )

		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = "fetch( self, mode: str='events', status: str='open', category: str='', source: str='', limit: int=20, days: int=30, start_date: str='', end_date: str='', time: int=20 ) ->  Dict[ str, Any ]"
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
			if required is None:
				required = list( parameters.keys( ) )
			
			return { 'name': function.strip( ),
					'description': f'{description.strip( )} This function uses the '
					               f'{tool.strip( )} '
					               f'service.',
					'parameters': { 'type': 'object', 'properties': parameters,
							'required': required } }
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'EarthObservatory'
			exception.method = 'create_schema( self, function: str, tool: str, description: str, parameters: dict, required: list[ str ] ) -> Dict[ str, str ] | None'
			Logger( ).write( exception )
			raise exception
