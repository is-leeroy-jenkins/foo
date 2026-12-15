"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_bbox.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_bbox.py' company='Terry D. Eppler'>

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
    validate_bbox.py — USGSTheNationalMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math
from typing import Any, Dict, Optional, Pattern, List, Tuple

def validate_bbox( bbox: str ) -> str:
	"""Validate and serialize geographic bounds.

	Purpose:
	    Allow an empty selection; otherwise parse four finite coordinates, check geographic
	    ranges and strict axis ordering, and serialize the numeric values.

	Args:
	    bbox (str): Optional comma-separated minx,miny,maxx,maxy bounds; finite longitude within
	        -180 through 180 and latitude within -90 through 90, with strictly increasing
	        bounds.

	Returns:
	    str: Comma-separated floating-point bounds, or an empty string.

	Raises:
	    Exception: Raised when the bounds cannot be parsed or violate geographic constraints.
	"""
	try:
		value = ( bbox or '' ).strip( )

		if not value:
			return ''

		parts = [ part.strip( ) for part in value.split( ',' ) ]

		if len( parts ) != 4:
			raise ValueError( 'bbox must use minx,miny,maxx,maxy format.' )

		numbers = [ float( part ) for part in parts ]
		if not all( math.isfinite( number ) for number in numbers ):
			raise ValueError( 'bbox coordinates must be finite.' )
		minx, miny, maxx, maxy = numbers
		if not (-180 <= minx <= 180 and -180 <= maxx <= 180):
			raise ValueError( 'bbox longitude must be between -180 and 180.' )
		if not (-90 <= miny <= 90 and -90 <= maxy <= 90):
			raise ValueError( 'bbox latitude must be between -90 and 90.' )

		if minx >= maxx:
			raise ValueError( 'bbox minx must be less than maxx.' )

		if miny >= maxy:
			raise ValueError( 'bbox miny must be less than maxy.' )

		return ','.join( [ str( number ) for number in numbers ] )

	except Exception as e:
		raise
