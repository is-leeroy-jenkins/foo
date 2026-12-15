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
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from langchain_core.documents import Document
from langchain_googledrive.retrievers import GoogleDriveRetriever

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

class GoogleDrive( Fetcher ):
	"""Google Drive document retriever.

	Purpose:
	    Construct and invoke LangChain GoogleDriveRetriever using configured credential paths,
	    query templates, folder and MIME filters, and document or snippet mode.

	Attributes:
	    fetcher (Optional[GoogleDriveRetriever]): Active LangChain Google Drive retriever.
	    documents (Optional[List[Document]]): Documents returned by the latest retrieval.
	    num_results (Optional[int]): Requested maximum results.
	    folder_id (Optional[str]): Target Drive folder identifier.
	    template (Optional[str]): Selected Drive query template.
	    query (Optional[str]): Original search text.
	    mime_type (Optional[str]): Optional MIME filter.
	    mode (Optional[str]): Document or snippet retrieval mode.
	    credentials_path (Optional[str]): Configured Google account credential file path.
	    token_path (Optional[str]): Configured Drive token file path.
	    retriever_kwargs (Optional[Dict[str, Any]]): Options assembled for retriever construction.
	    invoke_query (Optional[str]): Effective query, including wildcard fallback where supported.
	"""
	fetcher: Optional[ GoogleDriveRetriever ]
	documents: Optional[ List[ Document ] ]
	num_results: Optional[ int ]
	folder_id: Optional[ str ]
	template: Optional[ str ]
	query: Optional[ str ]
	mime_type: Optional[ str ]
	mode: Optional[ str ]
	credentials_path: Optional[ str ]
	token_path: Optional[ str ]
	retriever_kwargs: Optional[ Dict[ str, Any ] ]
	invoke_query: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize Google Drive retrieval state.

		Purpose:
		    Load configured folder and credential paths, initialize a ten-result document search
		    using the gdrive-query template, and prepare empty retriever state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.fetcher = None
		self.documents = [ ]
		self.query = ''
		self.template = 'gdrive-query'
		self.folder_id = cfg.GOOGLE_DRIVE_FOLDER_ID or 'root'
		self.num_results = 10
		self.mime_type = None
		self.mode = 'documents'
		self.credentials_path = cfg.GOOGLE_ACCOUNT_FILE
		self.token_path = cfg.GOOGLE_DRIVE_TOKEN_PATH
		self.retriever_kwargs = { }
		self.invoke_query = ''
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed Google Drive members.

		Purpose:
		    Provide the explicit member names returned by dir(), including option properties and retrieval.

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'fetcher', 'documents', 'num_results', 'folder_id', 'template', 'query',
				'mime_type', 'mode', 'credentials_path', 'token_path', 'retriever_kwargs',
				'invoke_query', 'mime_options', 'template_options', 'mode_options', 'fetch' ]
	
	@property
	def mime_options( self ) -> List[ str ]:
		"""Return MIME filter options.

		Purpose:
		    Expose MIME types supported by the wrapper, including a blank option for no filter.

		Returns:
		    List[str]: Supported MIME filter strings.
		"""
		return [ '', 'text/text', 'text/plain', 'text/html', 'text/csv', 'text/markdown',
				'image/png', 'image/jpeg', 'application/epub+zip', 'application/pdf',
				'application/rtf', 'application/vnd.google-apps.document',
				'application/vnd.google-apps.presentation',
				'application/vnd.google-apps.spreadsheet', 'application/vnd.google.colaboratory',
				'application/vnd.openxmlformats-officedocument.presentationml.presentation',
				'application/vnd.openxmlformats-officedocument.wordprocessingml.document', ]
	
	@property
	def template_options( self ) -> List[ str ]:
		"""Return Drive query templates.

		Purpose:
		    Expose the supported folder, text, name, and MIME query templates.

		Returns:
		    List[str]: Supported template identifiers.
		"""
		return [ 'gdrive-all-in-folder', 'gdrive-query', 'gdrive-by-name',
				'gdrive-query-in-folder', 'gdrive-mime-type', 'gdrive-mime-type-in-folder',
				'gdrive-query-with-mime-type', 'gdrive-query-with-mime-type-and-folder', ]
	
	@property
	def mode_options( self ) -> List[ str ]:
		"""Return retrieval mode options.

		Purpose:
		    Expose the document and snippet modes accepted by fetch.

		Returns:
		    List[str]: documents and snippets.
		"""
		return [ 'documents', 'snippets' ]
	
	def fetch( self, question: str, folder_id: str='root', results: int=10,
			template: str='gdrive-query', mime_type: str=None,
			mode: str='documents' ) -> List[ Document ] | None:
		"""Retrieve matching Google Drive documents.

		Purpose:
		    Validate the selected template, mode, result range, and optional MIME filter.
		    Use a wildcard for an empty query in supported folder or MIME templates, construct the
		    retriever with configured credential paths, and invoke it.

		Args:
		    question (str): Search text; may be empty for all-in-folder or MIME-only templates.
		    folder_id (str): Nonblank target folder identifier. Defaults to root.
		    results (int): Requested result count from 1 through 100. Defaults to 10.
		    template (str): Supported query template identifier. Defaults to gdrive-query.
		    mime_type (str | None): Optional supported MIME filter. Defaults to None.
		    mode (str): documents or snippets. Defaults to documents.

		Returns:
		    List[Document]: Documents returned by the LangChain retriever.

		Raises:
		    Error: Raised when validation, retriever construction, or retrieval fails.
		"""
		try:
			throw_if( 'template', template )
			throw_if( 'folder_id', folder_id )
			throw_if( 'results', results )
			throw_if( 'mode', mode )
			self.query = question
			self.folder_id = folder_id
			self.num_results = results
			self.template = template
			self.mime_type = mime_type
			self.mode = mode
			if self.num_results < 1 or self.num_results > 100:
				raise ValueError( 'results must be between 1 and 100.' )
			
			if self.template not in self.template_options:
				raise ValueError( f'Unsupported Google Drive template: {self.template}' )
			
			if self.mode not in self.mode_options:
				raise ValueError( f'Unsupported Google Drive mode: {self.mode}' )
			
			if self.mime_type and self.mime_type not in self.mime_options:
				raise ValueError( f'Unsupported Google Drive MIME type: {self.mime_type}' )
			
			self.invoke_query = self.query
			if not self.invoke_query:
				if self.template in ('gdrive-all-in-folder', 'gdrive-mime-type',
						'gdrive-mime-type-in-folder'):
					self.invoke_query = '*'
				else:
					throw_if( 'question', question )
			
			self.retriever_kwargs = { 'folder_id': self.folder_id, 'template': self.template,
					'num_results': self.num_results, 'mode': self.mode, }
			
			if self.mime_type:
				self.retriever_kwargs[ 'mime_type' ] = self.mime_type
			
			if self.credentials_path:
				self.retriever_kwargs[ 'credentials_path' ] = self.credentials_path
			
			if self.token_path:
				self.retriever_kwargs[ 'token_path' ] = self.token_path
			
			self.fetcher = GoogleDriveRetriever( **self.retriever_kwargs )
			self.documents = self.fetcher.invoke( self.invoke_query )
			return self.documents
		
		except Exception as e:
			exception = Error( e )
			exception.module = 'fetchers'
			exception.cause = 'GoogleDrive'
			exception.method = "fetch( self, question: str, **args ) -> List[ Document ] | None"
			Logger( ).write( exception )
			raise exception
