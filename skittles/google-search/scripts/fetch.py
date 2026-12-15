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
    fetch.py — GoogleSearch skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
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

def fetch( keywords: str, results: int=10, start: int=1, exact_terms: str='', exclude_terms: str='', file_type: str='', date_restrict: str='', gl: str='', lr: str='', safe: str='off', search_type: str='', site_search: str='', site_search_filter: str='', sort: str='', img_size: str='', img_type: str='', img_color_type: str='', img_dominant_color: str='', time: int=10, cse_id: str=None ) ->  Dict[ str, Any ] | None:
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
	    Exception: Raised when validation, HTTP retrieval, or JSON decoding fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.api_key = os.getenv( 'GOOGLE_API_KEY' )
	state.cse_id = os.getenv( 'GOOGLE_CSE_ID' )
	state.re_tag = re.compile( r'<[^>]+>' )
	state.re_ws = re.compile( r'\s+' )
	state.url = 'https://customsearch.googleapis.com/customsearch/v1'
	state.headers = { }
	state.timeout = 10
	state.keywords = None
	state.params = { }
	state.payload = { }
	state.response = None
	state.result = { }
	state.results = 10
	state.start = 1
	state.exact_terms = None
	state.exclude_terms = None
	state.file_type = None
	state.date_restrict = None
	state.gl = None
	state.lr = None
	state.safe = 'off'
	state.search_type = None
	state.site_search = None
	state.site_search_filter = None
	state.sort = None
	state.img_size = None
	state.img_type = None
	state.img_color_type = None
	state.img_dominant_color = None
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'
	try:
		throw_if( 'results', results )
		throw_if( 'start', start )
		throw_if( 'keywords', keywords )
		if cse_id:
			throw_if( 'cse_id', cse_id )
			state.cse_id = cse_id

		throw_if( 'time', time )
		state.timeout = time
		state.keywords = keywords
		state.results = results
		state.start = start
		if state.results < 1:
			raise ValueError( 'results must be greater than or equal to 1.' )

		if state.results > 10:
			raise ValueError( 'results cannot exceed 10 for one Google Custom Search' )

		if state.start < 1:
			raise ValueError( 'start must be greater than or equal to 1.' )

		if state.start > 91:
			raise ValueError( 'start cannot exceed 91 when requesting up to 10 results.' )

		state.exact_terms = exact_terms
		state.exclude_terms = exclude_terms
		state.file_type = file_type
		state.date_restrict = date_restrict
		state.gl = gl
		state.lr = lr
		state.safe = safe
		state.search_type = search_type
		state.site_search = site_search
		state.site_search_filter = site_search_filter
		state.sort = sort
		state.img_size = img_size
		state.img_type = img_type
		state.img_color_type = img_color_type
		state.img_dominant_color = img_dominant_color
		state.params = { 'q': state.keywords, 'key': state.api_key, 'cx': state.cse_id,
				'num': state.results, 'start': state.start, 'safe': state.safe }

		if state.exact_terms:
			state.params[ 'exactTerms' ] = state.exact_terms

		if state.exclude_terms:
			state.params[ 'excludeTerms' ] = state.exclude_terms

		if state.file_type:
			state.params[ 'fileType' ] = state.file_type

		if state.date_restrict:
			state.params[ 'dateRestrict' ] = state.date_restrict

		if state.gl:
			state.params[ 'gl' ] = state.gl

		if state.lr:
			state.params[ 'lr' ] = state.lr

		if state.search_type:
			state.params[ 'searchType' ] = state.search_type

		if state.site_search:
			state.params[ 'siteSearch' ] = state.site_search

		if state.site_search_filter:
			state.params[ 'siteSearchFilter' ] = state.site_search_filter

		if state.sort:
			state.params[ 'sort' ] = state.sort

		if state.search_type.lower( ) == 'image':
			if state.img_size:
				state.params[ 'imgSize' ] = state.img_size

			if state.img_type:
				state.params[ 'imgType' ] = state.img_type

			if state.img_color_type:
				state.params[ 'imgColorType' ] = state.img_color_type

			if state.img_dominant_color:
				state.params[ 'imgDominantColor' ] = state.img_dominant_color

		state.response = requests.get( url=state.url, params=state.params, headers=state.headers,
			timeout=state.timeout )

		state.response.raise_for_status( )
		state.payload = state.response.json( )
		state.result = state.payload
		return state.result

	except Exception as exc:
		raise
