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

class TheNews( Fetcher ):
	"""The News API article and source retriever.

	Purpose:
	    Construct endpoint-specific news queries using configured credentials and return decoded
	    JSON for article searches, top news, grouped headlines, and source listings.

	Attributes:
	    agents (Optional[str]): Configured HTTP user-agent.
	    url (Optional[str]): Base news API URL.
	    response (Optional[Response]): Latest HTTP response.
	    api_key (Optional[str]): News API token loaded from configuration.
	    params (Optional[Dict[str, Any]]): Parameters submitted to the latest endpoint, including
	        the API token.
	    endpoint (Optional[str]): Selected news endpoint.
	    limit (Optional[int]): Requested article count.
	    page (Optional[int]): Requested result page.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	    result (Optional[Result]): Inherited result placeholder; fetch returns decoded JSON
	        directly.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    query (str): Article search expression.
	    language (str): Language filter.
	    categories (str): Included article or source categories.
	    exclude_categories (str): Excluded categories.
	    locale (str): Locale filter for top news and headlines.
	    domains (str): Included publisher domains.
	    exclude_domains (str): Excluded publisher domains.
	    source_ids (str): Included source identifiers.
	    exclude_source_ids (str): Excluded source identifiers.
	    published_after (str): Lower publication-date filter.
	    published_before (str): Upper publication-date filter.
	    published_on (str): Exact publication-date filter.
	    sort (str): Article ordering expression.
	    include_similar (bool): Whether grouped headlines include similar articles.
	    headlines_per_category (int): Requested headlines per category.
	    request_url (str): Complete URL of the selected news endpoint.
	"""
	agents: Optional[ str ]
	url: Optional[ str ]
	response: Optional[ Response ]
	api_key: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	endpoint: Optional[ str ]
	limit: Optional[ int ]
	page: Optional[ int ]
	query: str
	language: str
	categories: str
	exclude_categories: str
	locale: str
	domains: str
	exclude_domains: str
	source_ids: str
	exclude_source_ids: str
	published_after: str
	published_before: str
	published_on: str
	sort: str
	include_similar: bool
	headlines_per_category: int
	request_url: str
	
	def __init__( self ) -> None:
		"""Initialize news retrieval configuration.

		Purpose:
		    Load the API token and user-agent from configuration, set the news endpoint defaults, and
		    prepare HTTP headers and request state without sending a request.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.timeout = 10
		self.url = 'https://api.thenewsapi.com/v1/news'
		self.response = None
		self.result = None
		self.headers = { }
		self.params = { }
		self.endpoint = 'all'
		self.limit = 10
		self.page = 1
		self.query = ''
		self.language = 'en'
		self.categories = ''
		self.exclude_categories = ''
		self.locale = ''
		self.domains = ''
		self.exclude_domains = ''
		self.source_ids = ''
		self.exclude_source_ids = ''
		self.published_after = ''
		self.published_before = ''
		self.published_on = ''
		self.sort = 'published_at'
		self.include_similar = True
		self.headlines_per_category = 6
		self.request_url = ''
		self.api_key = cfg.THENEWS_API_KEY
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed news retrieval members.

		Purpose:
		    Provide the explicit attribute and method names returned by dir().

		Returns:
		    List[str]: Ordered news retrieval member names.
		"""
		return [ 'api_key', 'url', 'timeout', 'headers', 'endpoint', 'limit', 'page', 'params',
				'query', 'language', 'categories', 'exclude_categories', 'locale', 'domains',
				'exclude_domains', 'source_ids', 'exclude_source_ids', 'published_after',
				'published_before', 'published_on', 'sort', 'include_similar',
				'headlines_per_category', 'request_url', 'fetch', ]
	
	def fetch( self, endpoint: str='all', query: str='', language: str='en', categories: str='',
			exclude_categories: str='', locale: str='', domains: str='', exclude_domains: str='',
			source_ids: str='', exclude_source_ids: str='', published_after: str='',
			published_before: str='', published_on: str='', sort: str='published_at',
			limit: int=10, page: int=1, include_similar: bool=True,
			headlines_per_category: int=6, time: int=10 ) -> Dict[ str, Any ]:
		"""Retrieve news articles, headlines, or sources.

		Purpose:
		    Select the requested endpoint, assemble only its applicable filters with the configured
		    API token, send an HTTP GET request, check its status, and return decoded JSON.

		Args:
		    endpoint (str): Supported endpoint: all, top, headlines, or sources. Defaults to 'all'.
		    query (str): Article search expression for all and top. Defaults to an empty string.
		    language (str): Language filter. Defaults to 'en'.
		    categories (str): Included categories for all, top, and sources. Defaults to an empty
		        string.
		    exclude_categories (str): Excluded categories for all, top, and sources. Defaults to an
		        empty string.
		    locale (str): Locale filter for top and headlines. Defaults to an empty string.
		    domains (str): Included publisher domains for article and headline retrieval. Defaults to
		        an empty string.
		    exclude_domains (str): Excluded publisher domains for article and headline retrieval.
		        Defaults to an empty string.
		    source_ids (str): Included source identifiers for article and headline retrieval. Defaults
		        to an empty string.
		    exclude_source_ids (str): Excluded source identifiers for article and headline retrieval.
		        Defaults to an empty string.
		    published_after (str): Lower publication-date filter for all and top. Defaults to an empty
		        string.
		    published_before (str): Upper publication-date filter for all and top. Defaults to an
		        empty string.
		    published_on (str): Exact publication-date filter for article and headline retrieval.
		        Defaults to an empty string.
		    sort (str): Article sort expression for all and top. Defaults to 'published_at'.
		    limit (int): Requested article count for all and top. Defaults to 10.
		    page (int): Requested result page for all, top, and sources. Defaults to 1.
		    include_similar (bool): Include similar articles in headlines mode. Defaults to True.
		    headlines_per_category (int): Requested headlines per category in headlines mode. Defaults
		        to 6.
		    time (int): HTTP request timeout in seconds. Defaults to 10.

		Returns:
		    Dict[str, Any]: Decoded provider JSON, whose structure depends on the endpoint.

		Raises:
		    Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
		"""
		try:
			throw_if( 'endpoint', endpoint )
			throw_if( 'time', time )
			throw_if( 'limit', limit )
			throw_if( 'page', page )
			throw_if( 'headlines_per_category', headlines_per_category )
			throw_if( 'include_similar', include_similar )
			self.include_similar = include_similar
			self.headlines_per_category = headlines_per_category
			self.endpoint = endpoint
			self.timeout = time
			self.limit = limit
			self.page = page
			self.query = query
			self.language = language
			self.categories = categories
			self.exclude_categories = exclude_categories
			self.locale = locale
			self.domains = domains
			self.exclude_domains = exclude_domains
			self.source_ids = source_ids
			self.exclude_source_ids = exclude_source_ids
			self.published_after = published_after
			self.published_before = published_before
			self.published_on = published_on
			self.sort = sort
			valid_endpoints = { 'all', 'top', 'headlines', 'sources' }
			if self.endpoint not in valid_endpoints:
				raise ValueError( f"Unsupported endpoint '{self.endpoint}'. "
				                  f"Supported endpoints: "
				                  f"{', '.join( sorted( valid_endpoints ) )}." )
			
			self.params = { 'api_token': self.api_key }
			if self.endpoint in ('all', 'top'):
				if self.query:
					self.params[ 'search' ] = self.query
				
				if self.language:
					self.params[ 'language' ] = self.language
				
				if self.categories:
					self.params[ 'categories' ] = self.categories
				
				if self.exclude_categories:
					self.params[ 'exclude_categories' ] = self.exclude_categories
				
				if self.domains:
					self.params[ 'domains' ] = self.domains
				
				if self.exclude_domains:
					self.params[ 'exclude_domains' ] = self.exclude_domains
				
				if self.source_ids:
					self.params[ 'source_ids' ] = self.source_ids
				
				if self.exclude_source_ids:
					self.params[ 'exclude_source_ids' ] = self.exclude_source_ids
				
				if self.published_after:
					self.params[ 'published_after' ] = self.published_after
				
				if self.published_before:
					self.params[ 'published_before' ] = self.published_before
				
				if self.published_on:
					self.params[ 'published_on' ] = self.published_on
				
				if self.sort:
					self.params[ 'sort' ] = self.sort
				
				self.params[ 'limit' ] = self.limit
				self.params[ 'page' ] = self.page
				if self.endpoint == 'top' and self.locale:
					self.params[ 'locale' ] = self.locale
			
			elif self.endpoint == 'headlines':
				if self.locale:
					self.params[ 'locale' ] = self.locale
				
				if self.domains:
					self.params[ 'domains' ] = self.domains
				
				if self.exclude_domains:
					self.params[ 'exclude_domains' ] = self.exclude_domains
				
				if self.source_ids:
					self.params[ 'source_ids' ] = self.source_ids
				
				if self.exclude_source_ids:
					self.params[ 'exclude_source_ids' ] = self.exclude_source_ids
				
				if self.language:
					self.params[ 'language' ] = self.language
				
				if self.published_on:
					self.params[ 'published_on' ] = self.published_on
				
				self.params[ 'headlines_per_category' ] = self.headlines_per_category
				self.params[ 'include_similar' ] = 'true' if self.include_similar else 'false'
			
			elif self.endpoint == 'sources':
				if self.categories:
					self.params[ 'categories' ] = self.categories
				
				if self.exclude_categories:
					self.params[ 'exclude_categories' ] = self.exclude_categories
				
				if self.language:
					self.params[ 'language' ] = self.language
				
				self.params[ 'page' ] = self.page
			
			self.request_url = f'{self.url}/{self.endpoint}'
			self.response = requests.get( url=self.request_url, params=self.params,
				headers=self.headers, timeout=self.timeout )
			
			self.response.raise_for_status( )
			return self.response.json( )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'TheNews'
			exception.method = "fetch( self, **args ) -> Dict[ str, Any ]"
			Logger( ).write( exception )
			raise exception
