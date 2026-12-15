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
from langchain_community.retrievers import ArxivRetriever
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

class ArXiv( Fetcher ):
	"""arXiv scholarly document retriever.

	Purpose:
	    Configure and invoke LangChain ArxivRetriever for scholarly search, using constructor defaults unless per-request overrides are supplied.

	Attributes:
	    fetcher (Optional[ArxivRetriever]): Active LangChain arXiv retriever.
	    documents (Optional[List[Document]]): Documents returned by the latest search.
	    max_documents (Optional[int]): Default document limit.
	    full_documents (Optional[bool]): Default full-document retrieval flag.
	    include_metadata (Optional[bool]): Default all-metadata flag.
	    query (Optional[str]): Latest scholarly search query.
	    load_max_docs (int): Effective document limit for the current search.
	    get_full_documents (bool): Effective full-document retrieval flag.
	    load_all_available_meta (bool): Effective all-metadata flag.
	"""
	fetcher: Optional[ ArxivRetriever ]
	documents: Optional[ List[ Document ] ]
	max_documents: Optional[ int ]
	full_documents: Optional[ bool ]
	include_metadata: Optional[ bool ]
	query: Optional[ str ]
	load_max_docs: int
	get_full_documents: bool
	load_all_available_meta: bool
	
	def __init__( self, max_documents: int=5, full_documents: bool=False,
			include_metadata: bool=False ) -> None:
		"""Initialize arXiv retrieval defaults.

		Purpose:
		    Store the default document limit, full-document and metadata options,
		    and initialize retriever and response state without issuing a search.

		Args:
		    max_documents (int): Default maximum documents, 5.
		    full_documents (bool): Request full documents by default. Defaults to False.
		    include_metadata (bool): Load all available metadata by default. Defaults to False.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.fetcher = None
		self.documents = None
		self.query = None
		self.max_documents = max_documents
		self.full_documents = full_documents
		self.include_metadata = include_metadata
		self.load_max_docs = self.max_documents
		self.get_full_documents = self.full_documents
		self.load_all_available_meta = self.include_metadata
	
	def fetch( self, question: str, max_documents: int | None=None,
			full_documents: bool | None=None,
			include_metadata: bool | None=None ) -> List[ Document ] | None:
		"""Retrieve scholarly documents from arXiv.

		Purpose:
		    Resolve optional overrides against constructor defaults, construct ArxivRetriever,
		    invoke it with the query, and store the resulting documents.

		Args:
		    question (str): Nonblank scholarly search query.
		    max_documents (int | None): Document limit; defaults to None to use the constructor setting.
		    full_documents (bool | None): Full-document flag; defaults to None to use the constructor setting.
		    include_metadata (bool | None): All-metadata flag; defaults to None to use the constructor setting.

		Returns:
		    List[Document]: Documents returned by the LangChain retriever.

		Raises:
		    Error: Raised when validation, retriever construction, or retrieval fails.
		"""
		try:
			throw_if( 'question', question )
			self.query = question
			if max_documents is None:
				self.load_max_docs = self.max_documents
			else:
				throw_if( 'max_documents', max_documents )
				self.load_max_docs = max_documents
			
			if full_documents is None:
				self.get_full_documents = self.full_documents
			else:
				throw_if( 'full_documents', full_documents )
				self.get_full_documents = full_documents
			
			if include_metadata is None:
				self.load_all_available_meta = self.include_metadata
			else:
				throw_if( 'include_metadata', include_metadata )
				self.load_all_available_meta = include_metadata
			
			self.fetcher = ArxivRetriever( load_max_docs=self.load_max_docs,
				get_full_documents=self.get_full_documents,
				load_all_available_meta=self.load_all_available_meta )
			
			self.documents = self.fetcher.invoke( self.query )
			return self.documents
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'ArXiv'
			exception.method = 'fetch( self, **args ) -> List[ Document ] | None'
			Logger( ).write( exception )
			raise exception
