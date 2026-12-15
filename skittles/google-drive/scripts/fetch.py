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
    fetch.py — GoogleDrive skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import os
import csv
from typing import Any, Dict, Optional, Pattern, List, Tuple
from langchain_core.documents import Document
from langchain_googledrive.retrievers import GoogleDriveRetriever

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

def fetch( question: str, folder_id: str='root', results: int=10, template: str='gdrive-query', mime_type: str=None, mode: str='documents' ) -> List[ Document ] | None:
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
	    Exception: Raised when validation, retriever construction, or retrieval fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.fetcher = None
	state.documents = [ ]
	state.query = ''
	state.template = 'gdrive-query'
	state.folder_id = os.getenv( 'GOOGLE_DRIVE_FOLDER_ID' ) or 'root'
	state.num_results = 10
	state.mime_type = None
	state.mode = 'documents'
	state.credentials_path = os.getenv( 'GOOGLE_ACCOUNT_CREDENTIALS' )
	state.token_path = os.getenv( 'GOOGLE_DRIVE_TOKEN_PATH' )
	state.retriever_kwargs = { }
	state.invoke_query = ''

	def template_options( ) -> List[ str ]:
		"""Return Drive query templates.

		Purpose:
		    Expose the supported folder, text, name, and MIME query templates.

		Returns:
		    List[str]: Supported template identifiers.
		"""
		return [ 'gdrive-all-in-folder', 'gdrive-query', 'gdrive-by-name',
				'gdrive-query-in-folder', 'gdrive-mime-type', 'gdrive-mime-type-in-folder',
				'gdrive-query-with-mime-type', 'gdrive-query-with-mime-type-and-folder', ]

	def mode_options( ) -> List[ str ]:
		"""Return retrieval mode options.

		Purpose:
		    Expose the document and snippet modes accepted by fetch.

		Returns:
		    List[str]: documents and snippets.
		"""
		return [ 'documents', 'snippets' ]

	def mime_options( ) -> List[ str ]:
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

	try:
		throw_if( 'template', template )
		throw_if( 'folder_id', folder_id )
		throw_if( 'results', results )
		throw_if( 'mode', mode )
		state.query = question
		state.folder_id = folder_id
		state.num_results = results
		state.template = template
		state.mime_type = mime_type
		state.mode = mode
		if state.num_results < 1 or state.num_results > 100:
			raise ValueError( 'results must be between 1 and 100.' )

		if state.template not in template_options( ):
			raise ValueError( f'Unsupported Google Drive template: {state.template}' )

		if state.mode not in mode_options( ):
			raise ValueError( f'Unsupported Google Drive mode: {state.mode}' )

		if state.mime_type and state.mime_type not in mime_options( ):
			raise ValueError( f'Unsupported Google Drive MIME type: {state.mime_type}' )

		state.invoke_query = state.query
		if not state.invoke_query:
			if state.template in ('gdrive-all-in-folder', 'gdrive-mime-type',
					'gdrive-mime-type-in-folder'):
				state.invoke_query = '*'
			else:
				throw_if( 'question', question )

		state.retriever_kwargs = { 'folder_id': state.folder_id, 'template': state.template,
				'num_results': state.num_results, 'mode': state.mode, }

		if state.mime_type:
			state.retriever_kwargs[ 'mime_type' ] = state.mime_type

		if state.credentials_path:
			state.retriever_kwargs[ 'credentials_path' ] = state.credentials_path

		if state.token_path:
			state.retriever_kwargs[ 'token_path' ] = state.token_path

		state.fetcher = GoogleDriveRetriever( **state.retriever_kwargs )
		state.documents = state.fetcher.invoke( state.invoke_query )
		return state.documents

	except Exception as e:
		raise
