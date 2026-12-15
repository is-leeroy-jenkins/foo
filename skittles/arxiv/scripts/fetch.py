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
    fetch.py — ArXiv skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
from typing import Any, Dict, Optional, Pattern, List, Tuple
from langchain_community.retrievers import ArxivRetriever
from langchain_core.documents import Document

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

def fetch( question: str, max_documents: int | None=None, full_documents: bool | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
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
	    Exception: Raised when validation, retriever construction, or retrieval fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	constructor_max_documents = 5
	constructor_full_documents = False
	constructor_include_metadata = False
	state.fetcher = None
	state.documents = None
	state.query = None
	state.max_documents = constructor_max_documents
	state.full_documents = constructor_full_documents
	state.include_metadata = constructor_include_metadata
	state.load_max_docs = state.max_documents
	state.get_full_documents = state.full_documents
	state.load_all_available_meta = state.include_metadata
	try:
		throw_if( 'question', question )
		state.query = question
		if max_documents is None:
			state.load_max_docs = state.max_documents
		else:
			throw_if( 'max_documents', max_documents )
			state.load_max_docs = max_documents

		if full_documents is None:
			state.get_full_documents = state.full_documents
		else:
			throw_if( 'full_documents', full_documents )
			state.get_full_documents = full_documents

		if include_metadata is None:
			state.load_all_available_meta = state.include_metadata
		else:
			throw_if( 'include_metadata', include_metadata )
			state.load_all_available_meta = include_metadata

		state.fetcher = ArxivRetriever( load_max_docs=state.load_max_docs,
			get_full_documents=state.get_full_documents,
			load_all_available_meta=state.load_all_available_meta )

		state.documents = state.fetcher.invoke( state.query )
		return state.documents

	except Exception as e:
		raise
