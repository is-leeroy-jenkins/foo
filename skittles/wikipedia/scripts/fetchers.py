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


from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from langchain_community.retrievers import WikipediaRetriever
from langchain_core.documents import Document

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

class Wikipedia( Fetcher ):
	"""Wikipedia article retriever.

	Purpose:
	    Construct and invoke LangChain WikipediaRetriever to obtain article documents with
	    configurable language, document limit, and metadata options.

	Attributes:
	    fetcher (Optional[WikipediaRetriever]): Active LangChain Wikipedia retriever.
	    documents (Optional[List[Document]]): Documents returned by the latest search.
	    max_documents (Optional[int]): Default document limit.
	    include_metadata (Optional[bool]): Default all-metadata flag.
	    language (Optional[str]): Default Wikipedia language code.
	    query (Optional[str]): Latest search query.
	    lang (str): Effective language code for the current search.
	    load_max_docs (int): Effective document limit for the current search.
	    load_all_available_meta (bool): Effective all-metadata flag.
	"""
	fetcher: Optional[ WikipediaRetriever ]
	documents: Optional[ List[ Document ] ]
	max_documents: Optional[ int ]
	include_metadata: Optional[ bool ]
	language: Optional[ str ]
	query: Optional[ str ]
	lang: str
	load_max_docs: int
	load_all_available_meta: bool
	
	def __init__( self, language: str='en', max_documents: int=5,
			include_metadata: bool=False ) -> None:
		"""Initialize Wikipedia retrieval defaults.

		Purpose:
		    Store default language, document limit, and metadata options without issuing a search.

		Args:
		    language (str): Default Wikipedia language code, en.
		    max_documents (int): Default maximum documents, 5.
		    include_metadata (bool): Load all available metadata by default. Defaults to False.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.fetcher = None
		self.documents = None
		self.query = None
		self.language = language
		self.max_documents = max_documents
		self.include_metadata = include_metadata
		self.lang = self.language
		self.load_max_docs = self.max_documents
		self.load_all_available_meta = self.include_metadata
	
	def fetch( self, question: str, language: str | None=None, max_documents: int | None=None,
			include_metadata: bool | None=None ) -> List[ Document ] | None:
		"""Retrieve Wikipedia article documents.

		Purpose:
		    Resolve per-request overrides against constructor defaults, construct
		    WikipediaRetriever, invoke it with the search text, and store the resulting documents.

		Args:
		    question (str): Nonblank Wikipedia search query.
		    language (str | None): Wikipedia language code; defaults to None to use the constructor setting.
		    max_documents (int | None): Document limit; defaults to None to use the constructor setting.
		    include_metadata (bool | None): All-metadata flag; defaults to None to use the constructor setting.

		Returns:
		    List[Document]: Documents returned by the LangChain retriever.

		Raises:
		    Error: Raised when validation, retriever construction, or retrieval fails.
		"""
		try:
			throw_if( 'question', question )
			self.query = question
			
			if language is None:
				self.lang = self.language
			else:
				throw_if( 'language', language )
				self.lang = language
			
			if max_documents is None:
				self.load_max_docs = self.max_documents
			else:
				throw_if( 'max_documents', max_documents )
				self.load_max_docs = max_documents
			
			if include_metadata is None:
				self.load_all_available_meta = self.include_metadata
			else:
				throw_if( 'include_metadata', include_metadata )
				self.load_all_available_meta = include_metadata
			
			self.fetcher = WikipediaRetriever( lang=self.lang, load_max_docs=self.load_max_docs,
				load_all_available_meta=self.load_all_available_meta )
			
			self.documents = self.fetcher.invoke( input=self.query )
			return self.documents
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'Wikipedia'
			exception.method = 'fetch( self, **args ) -> List[ Document ] | None'
			Logger( ).write( exception )
			raise exception
