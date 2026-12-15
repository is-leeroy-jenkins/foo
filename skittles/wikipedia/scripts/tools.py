'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                tools.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="tools.py" company="Terry D. Eppler">

	     tools.py
	     Copyright ©  2025 Terry Eppler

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
    tools.py
  </summary>
  ******************************************************************************************
  '''

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from langchain_core.documents import Document
from .fetchers import Wikipedia


def wikipedia_fetch( question: str, language: str | None=None, max_documents: int | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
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
	provider = Wikipedia( )
	return provider.fetch( question=question, language=language, max_documents=max_documents, include_metadata=include_metadata )

TOOL_SCHEMAS = [
    {
        "name": "wikipedia_fetch",
        "description": "Retrieve Wikipedia article documents.",
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Nonblank Wikipedia search query."
                },
                "language": {
                    "anyOf": [
                        {
                            "type": "string"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Wikipedia language code; defaults to None to use the constructor setting."
                },
                "max_documents": {
                    "anyOf": [
                        {
                            "type": "integer"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Document limit; defaults to None to use the constructor setting."
                },
                "include_metadata": {
                    "anyOf": [
                        {
                            "type": "boolean"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "All-metadata flag; defaults to None to use the constructor setting."
                }
            },
            "required": [
                "question"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'wikipedia_fetch': wikipedia_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'wikipedia_fetch' ]
