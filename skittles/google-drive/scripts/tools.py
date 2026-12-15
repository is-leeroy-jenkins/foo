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
from .fetchers import GoogleDrive


def google_drive_mime_options( ) -> List[ str ]:
	"""Return MIME filter options.
	
	Purpose:
	   Expose MIME types supported by the wrapper, including a blank option for no filter.
	
	Returns:
	   List[str]: Supported MIME filter strings.
	"""
	provider = GoogleDrive( )
	return provider.mime_options( )


def google_drive_template_options( ) -> List[ str ]:
	"""Return Drive query templates.
	
	Purpose:
	   Expose the supported folder, text, name, and MIME query templates.
	
	Returns:
	   List[str]: Supported template identifiers.
	"""
	provider = GoogleDrive( )
	return provider.template_options( )


def google_drive_mode_options( ) -> List[ str ]:
	"""Return retrieval mode options.
	
	Purpose:
	   Expose the document and snippet modes accepted by fetch.
	
	Returns:
	   List[str]: documents and snippets.
	"""
	provider = GoogleDrive( )
	return provider.mode_options( )


def google_drive_fetch( question: str, folder_id: str='root', results: int=10, template: str='gdrive-query', mime_type: str=None, mode: str='documents' ) -> List[ Document ] | None:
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
	provider = GoogleDrive( )
	return provider.fetch( question=question, folder_id=folder_id, results=results, template=template, mime_type=mime_type, mode=mode )

TOOL_SCHEMAS = [
    {
        "name": "google_drive_mime_options",
        "description": "Return MIME filter options.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "google_drive_template_options",
        "description": "Return Drive query templates.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "google_drive_mode_options",
        "description": "Return retrieval mode options.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "google_drive_fetch",
        "description": "Retrieve matching Google Drive documents.",
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Search text; may be empty for all-in-folder or MIME-only templates."
                },
                "folder_id": {
                    "type": "string",
                    "description": "Nonblank target folder identifier. Defaults to root."
                },
                "results": {
                    "type": "integer",
                    "description": "Requested result count from 1 through 100. Defaults to 10."
                },
                "template": {
                    "type": "string",
                    "description": "Supported query template identifier. Defaults to gdrive-query."
                },
                "mime_type": {
                    "anyOf": [
                        {
                            "type": "string"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Optional supported MIME filter. Defaults to None."
                },
                "mode": {
                    "type": "string",
                    "description": "documents or snippets. Defaults to documents."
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
	'google_drive_mime_options': google_drive_mime_options,
	'google_drive_template_options': google_drive_template_options,
	'google_drive_mode_options': google_drive_mode_options,
	'google_drive_fetch': google_drive_fetch,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'google_drive_mime_options', 'google_drive_template_options', 'google_drive_mode_options', 'google_drive_fetch' ]
