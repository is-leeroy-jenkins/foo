"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_resource_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_resource_rows.py' company='Terry D. Eppler'>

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
    shape_resource_rows.py — OpenAQ skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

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

def shape_resource_rows( payload: Any, resource_name: str ) -> List[ Dict[ str, Any ] ]:
	"""Shape OpenAQ resource metadata.

	Purpose:
	    Extract identifier, name, display name, code, resource label and date bounds; include
	    parameter count and first parameter for nonempty parameter lists.

	Args:
	    payload (Any): Decoded provider response.
	    resource_name (str): Nonblank resource label.

	Returns:
	    List[Dict[str, Any]]: Display-oriented resource metadata rows.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""

	def coalesce_results( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract OpenAQ result objects.

		Purpose:
		    Filter a list payload or a dictionary's results list to dictionaries; return an empty
		    list for other input.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted result dictionaries.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if payload is None:
				return [ ]

			if isinstance( payload, list ):
				return [ item for item in payload if isinstance( item, dict ) ]

			if not isinstance( payload, dict ):
				return [ ]

			results = payload.get( 'results', [ ] )

			if isinstance( results, list ):
				return [ item for item in results if isinstance( item, dict ) ]

			return [ ]

		except Exception as e:
			raise

	try:
		throw_if( 'resource_name', resource_name )

		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in coalesce_results( payload ):
			row = { 'Id': item.get( 'id', '' ), 'Name': item.get( 'name', '' ),
					'Display Name': (
							item.get( 'displayName', None ) or item.get( 'display_name',
						None ) or item.get( 'name', '' )),
					'Code': item.get( 'code', '' ), 'Resource': resource_name,
					'First Datetime': item.get( 'datetimeFirst', '' ),
					'Last Datetime': item.get( 'datetimeLast', '' ) }

			parameters = item.get( 'parameters', [ ] )
			if isinstance( parameters, list ) and parameters:
				row[ 'Parameter Count' ] = len( parameters )
				row[ 'First Parameter' ] = (parameters[ 0 ].get( 'name', '' ) if isinstance(
					parameters[ 0 ], dict ) else '')

			rows.append( row )

		return rows

	except Exception as e:
		raise
