"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                object_ids.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='object_ids.py' company='Terry D. Eppler'>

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
    object_ids.py — AstroQuery skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
from typing import Any, Dict, Optional, Pattern, List, Tuple
from astropy.table import Table
from astroquery.simbad import Simbad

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

def object_ids( name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
	"""Retrieve alternate SIMBAD identifiers.

	Purpose:
	    Set the SIMBAD row limit, query identifiers for the named object, and convert the result
	    table to text records.

	Args:
	    name (str): Nonblank object name.
	    row_limit (int): SIMBAD row limit. Defaults to 100.

	Returns:
	    Dict[str, Any]: Mode, object query, row limit, column names, and string-valued row
	        dictionaries; empty columns and rows if no table is returned.

	Raises:
	    Exception: Raised when argument validation, provider retrieval, or response processing
	        fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.url = None
	state.radius = None
	state.name = None
	state.right_ascension = None
	state.declination = None
	state.params = { }
	state.row_limit = 100
	state.radius_unit = 'deg'
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	state.headers = { }
	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	def table_to_records( table: Table | None ) -> List[ Dict[ str, Any ] ]:
		"""Convert an Astropy table to text records.

		Purpose:
		    Convert each cell to a string, substituting an empty string for individual conversion
		    failures; return no records for None.

		Args:
		    table (Table | None): Astropy table or None.

		Returns:
		    List[Dict[str, Any]]: Row dictionaries containing string values.

		Raises:
		    Exception: Raised when table-level conversion fails.
		"""
		try:
			if table is None:
				return [ ]

			records: List[ Dict[ str, Any ] ] = [ ]
			for row in table:
				record: Dict[ str, Any ] = { }
				for col in table.colnames:
					try:
						value = row[ col ]
						record[ str( col ) ] = str( value )
					except Exception:
						record[ str( col ) ] = ''
				records.append( record )

			return records

		except Exception as exc:
			raise

	try:
		throw_if( 'name', name )
		state.name = name
		throw_if( 'row_limit', row_limit )
		state.row_limit = row_limit

		simbad = Simbad( )
		simbad.ROW_LIMIT = state.row_limit
		result_table = simbad.query_objectids( state.name )

		return { 'mode': 'object_ids', 'query': state.name, 'row_limit': state.row_limit,
				'columns': list( result_table.colnames ) if result_table is not None else [ ],
				'rows': table_to_records( result_table ), }

	except Exception as exc:
		raise
