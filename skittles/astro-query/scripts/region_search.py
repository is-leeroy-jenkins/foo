"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                region_search.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='region_search.py' company='Terry D. Eppler'>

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
    region_search.py — AstroQuery skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
from typing import Any, Dict, Optional, Pattern, List, Tuple
from astropy import units as u
from astropy.coordinates import SkyCoord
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

def region_search( ra: str, dec: str, radius: float=0.5, radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None:
	"""Retrieve SIMBAD objects in a sky region.

	Purpose:
	    Construct a SkyCoord with hour-angle right ascension and degree declination, resolve the
	    radius unit, and query SIMBAD around the coordinate.

	Args:
	    ra (str): Nonblank right ascension interpreted as hour angle.
	    dec (str): Nonblank declination interpreted in degrees.
	    radius (float): Angular search radius. Defaults to 0.5.
	    radius_unit (str): deg, arcmin, or arcsec. Defaults to 'deg'.
	    row_limit (int): SIMBAD row limit. Defaults to 100.

	Returns:
	    Dict[str, Any]: Mode, coordinate values, radius, radius unit, row limit, column names,
	        and string-valued rows.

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
		throw_if( 'ra', ra )
		state.right_ascension = ra
		throw_if( 'dec', dec )
		state.declination = dec
		throw_if( 'radius', radius )
		state.radius = radius
		throw_if( 'radius_unit', radius_unit )
		state.radius_unit = radius_unit
		throw_if( 'row_limit', row_limit )
		state.row_limit = row_limit

		unit_map = { 'deg': u.deg, 'arcmin': u.arcmin, 'arcsec': u.arcsec, }

		active_unit = unit_map[ state.radius_unit ]			
		coord = SkyCoord( ra=state.right_ascension, dec=state.declination, unit=(u.hourangle,
				u.deg) )

		simbad = Simbad( )
		simbad.ROW_LIMIT = state.row_limit
		result_table = simbad.query_region( coordinates=coord, radius=state.radius * active_unit)

		return { 'mode': 'region_search', 'ra': state.right_ascension, 'dec': state.declination,
				'radius': state.radius, 'radius_unit': state.radius_unit,
				'row_limit': state.row_limit,
				'columns': list( result_table.colnames ) if result_table is not None else [ ],
				'rows': table_to_records( result_table ), }

	except Exception as exc:
		raise
