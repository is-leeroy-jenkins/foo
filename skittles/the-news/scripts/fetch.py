"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch.py' company='Terry D. Eppler'>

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
    fetch.py — TheNews skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch( endpoint: str='all', query: str='', language: str='en', categories: str='', exclude_categories: str='', locale: str='', domains: str='', exclude_domains: str='', source_ids: str='', exclude_source_ids: str='', published_after: str='', published_before: str='', published_on: str='', sort: str='published_at', limit: int=10, page: int=1, include_similar: bool=True, headlines_per_category: int=6, time: int=10 ) -> Dict[ str, Any ]:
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
	    Exception: Raised when validation, HTTP retrieval, or JSON decoding fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.timeout = 10
	state.url = 'https://api.thenewsapi.com/v1/news'
	state.response = None
	state.result = None
	state.headers = { }
	state.params = { }
	state.endpoint = 'all'
	state.limit = 10
	state.page = 1
	state.query = ''
	state.language = 'en'
	state.categories = ''
	state.exclude_categories = ''
	state.locale = ''
	state.domains = ''
	state.exclude_domains = ''
	state.source_ids = ''
	state.exclude_source_ids = ''
	state.published_after = ''
	state.published_before = ''
	state.published_on = ''
	state.sort = 'published_at'
	state.include_similar = True
	state.headlines_per_category = 6
	state.request_url = ''
	state.api_key = os.getenv( 'THENEWSAPI_API_KEY' )
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'
	try:
		throw_if( 'endpoint', endpoint )
		throw_if( 'time', time )
		throw_if( 'limit', limit )
		throw_if( 'page', page )
		throw_if( 'headlines_per_category', headlines_per_category )
		throw_if( 'include_similar', include_similar )
		state.include_similar = include_similar
		state.headlines_per_category = headlines_per_category
		state.endpoint = endpoint
		state.timeout = time
		state.limit = limit
		state.page = page
		state.query = query
		state.language = language
		state.categories = categories
		state.exclude_categories = exclude_categories
		state.locale = locale
		state.domains = domains
		state.exclude_domains = exclude_domains
		state.source_ids = source_ids
		state.exclude_source_ids = exclude_source_ids
		state.published_after = published_after
		state.published_before = published_before
		state.published_on = published_on
		state.sort = sort
		valid_endpoints = { 'all', 'top', 'headlines', 'sources' }
		if state.endpoint not in valid_endpoints:
			raise ValueError( f"Unsupported endpoint '{state.endpoint}'. "
			                  f"Supported endpoints: "
			                  f"{', '.join( sorted( valid_endpoints ) )}." )

		state.params = { 'api_token': state.api_key }
		if state.endpoint in ('all', 'top'):
			if state.query:
				state.params[ 'search' ] = state.query

			if state.language:
				state.params[ 'language' ] = state.language

			if state.categories:
				state.params[ 'categories' ] = state.categories

			if state.exclude_categories:
				state.params[ 'exclude_categories' ] = state.exclude_categories

			if state.domains:
				state.params[ 'domains' ] = state.domains

			if state.exclude_domains:
				state.params[ 'exclude_domains' ] = state.exclude_domains

			if state.source_ids:
				state.params[ 'source_ids' ] = state.source_ids

			if state.exclude_source_ids:
				state.params[ 'exclude_source_ids' ] = state.exclude_source_ids

			if state.published_after:
				state.params[ 'published_after' ] = state.published_after

			if state.published_before:
				state.params[ 'published_before' ] = state.published_before

			if state.published_on:
				state.params[ 'published_on' ] = state.published_on

			if state.sort:
				state.params[ 'sort' ] = state.sort

			state.params[ 'limit' ] = state.limit
			state.params[ 'page' ] = state.page
			if state.endpoint == 'top' and state.locale:
				state.params[ 'locale' ] = state.locale

		elif state.endpoint == 'headlines':
			if state.locale:
				state.params[ 'locale' ] = state.locale

			if state.domains:
				state.params[ 'domains' ] = state.domains

			if state.exclude_domains:
				state.params[ 'exclude_domains' ] = state.exclude_domains

			if state.source_ids:
				state.params[ 'source_ids' ] = state.source_ids

			if state.exclude_source_ids:
				state.params[ 'exclude_source_ids' ] = state.exclude_source_ids

			if state.language:
				state.params[ 'language' ] = state.language

			if state.published_on:
				state.params[ 'published_on' ] = state.published_on

			state.params[ 'headlines_per_category' ] = state.headlines_per_category
			state.params[ 'include_similar' ] = 'true' if state.include_similar else 'false'

		elif state.endpoint == 'sources':
			if state.categories:
				state.params[ 'categories' ] = state.categories

			if state.exclude_categories:
				state.params[ 'exclude_categories' ] = state.exclude_categories

			if state.language:
				state.params[ 'language' ] = state.language

			state.params[ 'page' ] = state.page

		state.request_url = f'{state.url}/{state.endpoint}'
		state.response = requests.get( url=state.request_url, params=state.params,
			headers=state.headers, timeout=state.timeout )

		state.response.raise_for_status( )
		return state.response.json( )

	except Exception as exc:
		raise
