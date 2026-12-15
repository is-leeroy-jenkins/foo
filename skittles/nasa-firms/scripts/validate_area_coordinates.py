"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_area_coordinates.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_area_coordinates.py' company='Terry D. Eppler'>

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
    validate_area_coordinates.py — Firms skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math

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

def validate_area_coordinates( area_coordinates: str='world' ) -> str:
	"""Validate the FIRMS geographic selector.

	Purpose:
	    Normalize world to lowercase or parse four finite geographic coordinates, require strict
	    west-to-east and south-to-north ordering, and serialize using general numeric format.

	Args:
	    area_coordinates (str): Case-insensitive world or comma-separated west,south,east,north
	        bounds; finite longitude from -180 through 180 and latitude from -90 through 90,
	        with strictly increasing axes. Defaults to 'world'.

	Returns:
	    str: World selector or comma-separated numeric bounds.

	Raises:
	    Exception: Raised when the supplied value fails validation.
	"""
	try:
		throw_if( 'area_coordinates', area_coordinates )
		value = area_coordinates.strip( )
		if value.lower( ) == 'world':
			return 'world'

		parts = [ part.strip( ) for part in value.split( ',' ) ]
		if len( parts ) != 4:
			raise ValueError( 'area_coordinates must be world or west,south,east,north.' )

		west, south, east, north = [ float( part ) for part in parts ]
		if not all( math.isfinite( x ) for x in (west, south, east, north) ):
			raise ValueError( 'area_coordinates must be finite.' )

		if west < -180.0 or west > 180.0:
			raise ValueError( 'west longitude must be between -180 and 180.' )

		if east < -180.0 or east > 180.0:
			raise ValueError( 'east longitude must be between -180 and 180.' )

		if south < -90.0 or south > 90.0:
			raise ValueError( 'south latitude must be between -90 and 90.' )

		if north < -90.0 or north > 90.0:
			raise ValueError( 'north latitude must be between -90 and 90.' )

		if west >= east:
			raise ValueError( 'west longitude must be less than east longitude.' )

		if south >= north:
			raise ValueError( 'south latitude must be less than north latitude.' )

		return f'{west:g},{south:g},{east:g},{north:g}'

	except Exception as e:
		raise
