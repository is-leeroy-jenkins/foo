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
    validate_bbox.py — EoNet skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math
from typing import Any, Dict, Optional, Pattern, List, Tuple

def validate_bbox( bbox: str ) -> str:
	"""Validate and serialize EONET bounding coordinates.

	Purpose:
	    Allow empty bounds; otherwise parse four finite values in EONET coordinate order,
	    enforce geographic ranges and strict axis ordering, and serialize the numeric values.

	Args:
	    bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
	        longitude within -180 through 180 and latitude within -90 through 90, with strictly
	        increasing west-to-east and south-to-north bounds.

	Returns:
	    str: Comma-separated floating-point bounds in EONET order, or an empty string.

	Raises:
	    Exception: Raised when bounding coordinates cannot be parsed or violate constraints.
	"""
	try:
		value = ( bbox or '' ).strip( )

		if not value:
			return ''

		parts = [ part.strip( ) for part in value.split( ',' ) ]

		if len( parts ) != 4:
			raise ValueError( 'bbox must use min_lon,max_lat,max_lon,min_lat format.' )

		numbers = [ float( part ) for part in parts ]
		if not all( math.isfinite( number ) for number in numbers ):
			raise ValueError( 'bbox coordinates must be finite.' )
		min_lon, max_lat, max_lon, min_lat = numbers

		if min_lon < -180.0 or min_lon > 180.0:
			raise ValueError( 'bbox min_lon must be between -180 and 180.' )

		if max_lon < -180.0 or max_lon > 180.0:
			raise ValueError( 'bbox max_lon must be between -180 and 180.' )

		if min_lat < -90.0 or min_lat > 90.0:
			raise ValueError( 'bbox min_lat must be between -90 and 90.' )

		if max_lat < -90.0 or max_lat > 90.0:
			raise ValueError( 'bbox max_lat must be between -90 and 90.' )

		if min_lon >= max_lon:
			raise ValueError( 'bbox min_lon must be less than max_lon.' )

		if min_lat >= max_lat:
			raise ValueError( 'bbox min_lat must be less than max_lat.' )

		return ','.join( [ str( number ) for number in numbers ] )

	except Exception as e:
		raise
