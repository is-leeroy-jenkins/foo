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

class GoogleSearch( Fetcher ):
	"""Google Custom Search JSON API retriever.

	Purpose:
	    Submit web or image search requests to the configured programmable search engine and retain
	    the decoded provider payload without transforming search records.

	Attributes:
	    keywords (Optional[str]): Latest search query.
	    url (Optional[str]): Custom Search JSON API endpoint.
	    re_tag (Optional[Pattern]): Compiled markup-removal expression retained by the wrapper.
	    re_ws (Optional[Pattern]): Compiled whitespace expression retained by the wrapper.
	    response (Optional[Response]): Latest HTTP response.
	    api_key (Optional[str]): Google API key loaded from configuration.
	    cse_id (Optional[str]): Configured or subsequently supplied programmable search engine
	        identifier.
	    params (Optional[Dict[str, Any]]): Latest request parameters, including credentials and
	        filters.
	    payload (Optional[Any]): Latest decoded JSON response.
	    results (Optional[int]): Requested number of results.
	    start (Optional[int]): One-based result start index.
	    exact_terms (Optional[str]): Required exact phrase.
	    exclude_terms (Optional[str]): Terms excluded from results.
	    file_type (Optional[str]): Requested file extension.
	    date_restrict (Optional[str]): Relative date restriction expression.
	    gl (Optional[str]): Country code used for geographic relevance.
	    lr (Optional[str]): Language restriction expression.
	    safe (Optional[str]): SafeSearch setting.
	    search_type (Optional[str]): Search type, including image search.
	    site_search (Optional[str]): Site to include or exclude.
	    site_search_filter (Optional[str]): Site inclusion or exclusion setting.
	    sort (Optional[str]): Provider sort expression.
	    img_size (Optional[str]): Image size filter.
	    img_type (Optional[str]): Image type filter.
	    img_color_type (Optional[str]): Image color type filter.
	    img_dominant_color (Optional[str]): Dominant image color filter.
	    agents (Optional[str]): Configured HTTP user-agent.
	    result (Optional[Dict[str, Any]]): Decoded JSON response assigned by fetch.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    timeout (Optional[int]): HTTP request timeout in seconds.
	"""
	keywords: Optional[ str ]
	url: Optional[ str ]
	re_tag: Optional[ Pattern ]
	re_ws: Optional[ Pattern ]
	response: Optional[ Response ]
	api_key: Optional[ str ]
	cse_id: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	payload: Optional[ Any ]
	results: Optional[ int ]
	start: Optional[ int ]
	exact_terms: Optional[ str ]
	exclude_terms: Optional[ str ]
	file_type: Optional[ str ]
	date_restrict: Optional[ str ]
	gl: Optional[ str ]
	lr: Optional[ str ]
	safe: Optional[ str ]
	search_type: Optional[ str ]
	site_search: Optional[ str ]
	site_search_filter: Optional[ str ]
	sort: Optional[ str ]
	img_size: Optional[ str ]
	img_type: Optional[ str ]
	img_color_type: Optional[ str ]
	img_dominant_color: Optional[ str ]
	agents: Optional[ str ]
	result: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize Custom Search configuration.

		Purpose:
		    Load the Google API key and search engine identifier from configuration, initialize the
		    endpoint, regular expressions, headers, and search defaults without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.api_key = cfg.GOOGLE_API_KEY
		self.cse_id = cfg.GOOGLE_CSE_ID
		self.re_tag = re.compile( r'<[^>]+>' )
		self.re_ws = re.compile( r'\s+' )
		self.url = 'https://customsearch.googleapis.com/customsearch/v1'
		self.headers = { }
		self.timeout = 10
		self.keywords = None
		self.params = { }
		self.payload = { }
		self.response = None
		self.result = { }
		self.results = 10
		self.start = 1
		self.exact_terms = None
		self.exclude_terms = None
		self.file_type = None
		self.date_restrict = None
		self.gl = None
		self.lr = None
		self.safe = 'off'
		self.search_type = None
		self.site_search = None
		self.site_search_filter = None
		self.sort = None
		self.img_size = None
		self.img_type = None
		self.img_color_type = None
		self.img_dominant_color = None
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed Custom Search members.

		Purpose:
		    Provide the explicit member names returned by dir().

		Returns:
		    List[str]: Ordered search configuration and retrieval member names.
		"""
		return [ 'keywords', 'url', 'timeout', 'headers', 'fetch', 'api_key', 'response',
				'payload', 'result', 'cse_id', 'params', 'agents', 'results',
				'start', 'exact_terms', 'exclude_terms', 'file_type', 'date_restrict',
				'gl', 'lr', 'safe', 'search_type', 'site_search', 'site_search_filter',
				'sort', 'img_size', 'img_type', 'img_color_type', 'img_dominant_color' ]
	
	def fetch( self, keywords: str, results: int=10, start: int=1, exact_terms: str='',
			exclude_terms: str='', file_type: str='', date_restrict: str='', gl: str='',
			lr: str='', safe: str='off', search_type: str='', site_search: str='',
			site_search_filter: str='', sort: str='', img_size: str='', img_type: str='',
			img_color_type: str='', img_dominant_color: str='', time: int=10,
			cse_id: str=None ) ->  Dict[ str, Any ] | None:
		"""Execute a Google Custom Search request.

		Purpose:
		    Validate the nonblank query and requested result bounds, retain any supplied search engine
		    override, assemble search filters, send an HTTP GET request, and store the decoded JSON
		    response. Image filters are included only for image searches.

		Args:
		    keywords (str): Nonblank search query.
		    results (int): Requested number of results, from 1 through 10. Defaults to 10.
		    start (int): One-based start index, from 1 through 91. Defaults to 1.
		    exact_terms (str): Required exact phrase. Defaults to an empty string.
		    exclude_terms (str): Excluded search terms. Defaults to an empty string.
		    file_type (str): File extension restriction. Defaults to an empty string.
		    date_restrict (str): Relative date restriction expression. Defaults to an empty string.
		    gl (str): Country code for geographic relevance. Defaults to an empty string.
		    lr (str): Language restriction expression. Defaults to an empty string.
		    safe (str): SafeSearch setting. Defaults to 'off'.
		    search_type (str): Search type; 'image' enables image filters. Defaults to an empty string
		        for web search.
		    site_search (str): Site to include or exclude. Defaults to an empty string.
		    site_search_filter (str): Site inclusion or exclusion setting. Defaults to an empty
		        string.
		    sort (str): Provider sort expression. Defaults to an empty string.
		    img_size (str): Image size filter. Defaults to an empty string.
		    img_type (str): Image type filter. Defaults to an empty string.
		    img_color_type (str): Image color type filter. Defaults to an empty string.
		    img_dominant_color (str): Dominant image color filter. Defaults to an empty string.
		    time (int): HTTP request timeout in seconds. Defaults to 10.
		    cse_id (str | None): Optional search engine override retained by the instance; defaults to
		        None to keep the current identifier.

		Returns:
		    Dict[str, Any]: Decoded Custom Search JSON response, without record normalization.

		Raises:
		    Error: Raised when validation, HTTP retrieval, or JSON decoding fails.
		"""
		try:
			throw_if( 'results', results )
			throw_if( 'start', start )
			throw_if( 'keywords', keywords )
			if cse_id:
				throw_if( 'cse_id', cse_id )
				self.cse_id = cse_id
			
			throw_if( 'time', time )
			self.timeout = time
			self.keywords = keywords
			self.results = results
			self.start = start
			if self.results < 1:
				raise ValueError( 'results must be greater than or equal to 1.' )
			
			if self.results > 10:
				raise ValueError( 'results cannot exceed 10 for one Google Custom Search' )
			
			if self.start < 1:
				raise ValueError( 'start must be greater than or equal to 1.' )
			
			if self.start > 91:
				raise ValueError( 'start cannot exceed 91 when requesting up to 10 results.' )
			
			self.exact_terms = exact_terms
			self.exclude_terms = exclude_terms
			self.file_type = file_type
			self.date_restrict = date_restrict
			self.gl = gl
			self.lr = lr
			self.safe = safe
			self.search_type = search_type
			self.site_search = site_search
			self.site_search_filter = site_search_filter
			self.sort = sort
			self.img_size = img_size
			self.img_type = img_type
			self.img_color_type = img_color_type
			self.img_dominant_color = img_dominant_color
			self.params = { 'q': self.keywords, 'key': self.api_key, 'cx': self.cse_id,
					'num': self.results, 'start': self.start, 'safe': self.safe }
			
			if self.exact_terms:
				self.params[ 'exactTerms' ] = self.exact_terms
			
			if self.exclude_terms:
				self.params[ 'excludeTerms' ] = self.exclude_terms
			
			if self.file_type:
				self.params[ 'fileType' ] = self.file_type
			
			if self.date_restrict:
				self.params[ 'dateRestrict' ] = self.date_restrict
			
			if self.gl:
				self.params[ 'gl' ] = self.gl
			
			if self.lr:
				self.params[ 'lr' ] = self.lr
			
			if self.search_type:
				self.params[ 'searchType' ] = self.search_type
			
			if self.site_search:
				self.params[ 'siteSearch' ] = self.site_search
			
			if self.site_search_filter:
				self.params[ 'siteSearchFilter' ] = self.site_search_filter
			
			if self.sort:
				self.params[ 'sort' ] = self.sort
			
			if self.search_type.lower( ) == 'image':
				if self.img_size:
					self.params[ 'imgSize' ] = self.img_size
				
				if self.img_type:
					self.params[ 'imgType' ] = self.img_type
				
				if self.img_color_type:
					self.params[ 'imgColorType' ] = self.img_color_type
				
				if self.img_dominant_color:
					self.params[ 'imgDominantColor' ] = self.img_dominant_color
			
			self.response = requests.get( url=self.url, params=self.params, headers=self.headers,
				timeout=self.timeout )
			
			self.response.raise_for_status( )
			self.payload = self.response.json( )
			self.result = self.payload
			return self.result
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'GoogleSearch'
			exception.method = "fetch( self, **args ) ->  Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
