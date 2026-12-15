"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_coordinates.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_coordinates.py' company='Terry D. Eppler'>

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
    validate_coordinates.py — OpenAQ skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math
from typing import Any, Dict, Optional, Pattern, List, Tuple

def validate_coordinates( coordinates: str='' ) -> str:
	"""Validate and serialize a coordinate pair.

	Purpose:
	    Allow blank or parse two finite numeric coordinates, validate geographic ranges, and
	    serialize latitude then longitude.

	Args:
	    coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
	        from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
	        empty string.

	Returns:
	    str: Comma-separated floating-point coordinates or an empty string.

	Raises:
	    Exception: Raised when the supplied value fails validation.
	"""
	try:
		value = ( coordinates or '' ).strip( )

		if not value:
			return ''

		parts = [ part.strip( ) for part in value.split( ',' ) ]

		if len( parts ) != 2:
			raise ValueError( 'coordinates must use latitude,longitude format.' )

		latitude = float( parts[ 0 ] )
		longitude = float( parts[ 1 ] )
		if not math.isfinite( latitude ) or not math.isfinite( longitude ):
			raise ValueError( 'coordinates must contain finite values.' )

		if latitude < -90.0 or latitude > 90.0:
			raise ValueError( 'coordinates latitude must be between -90 and 90.' )

		if longitude < -180.0 or longitude > 180.0:
			raise ValueError( 'coordinates longitude must be between -180 and 180.' )

		return f'{latitude},{longitude}'

	except Exception as e:
		raise
