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
    validate_bbox.py — OpenSky skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import math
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

def validate_bbox( lamin: float, lomin: float, lamax: float, lomax: float ) -> Tuple[ float, float, float, float ]:
	"""Validate a geographic bounding box.

	Purpose:
	    Validate all four coordinates and require strict increasing latitude and longitude
	    bounds.

	Args:
	    lamin (float): Finite minimum latitude from -90 through 90 degrees; booleans are
	        rejected.
	    lomin (float): Finite minimum longitude from -180 through 180 degrees; booleans are
	        rejected.
	    lamax (float): Finite maximum latitude from -90 through 90 degrees, greater than lamin;
	        booleans are rejected.
	    lomax (float): Finite maximum longitude from -180 through 180 degrees, greater than
	        lomin; booleans are rejected.

	Returns:
	    Tuple[float, float, float, float]: Original accepted minimum latitude, minimum
	        longitude, maximum latitude, and maximum longitude.

	Raises:
	    Exception: Raised when the supplied value fails validation.
	"""

	def validate_latitude( name: str, value: Any ) -> float:
		"""Validate a latitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic latitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite latitude from -90 through 90 degrees.

		Returns:
		    float: Original accepted numeric latitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -90.0 or value > 90.0:
				raise ValueError( f'{name} must be between -90 and 90.' )

			return value

		except Exception as exc:
			raise

	def validate_longitude( name: str, value: Any ) -> float:
		"""Validate a longitude value.

		Purpose:
		    Reject booleans, nonfinite values and values outside geographic longitude bounds.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Finite longitude from -180 through 180 degrees.

		Returns:
		    float: Original accepted numeric longitude.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if isinstance( value, bool ) or not math.isfinite( value ) or value < -180.0 or value > 180.0:
				raise ValueError( f'{name} must be between -180 and 180.' )

			return value

		except Exception as exc:
			raise

	try:
		min_lat = validate_latitude( 'lamin', lamin )
		min_lon = validate_longitude( 'lomin', lomin )
		max_lat = validate_latitude( 'lamax', lamax )
		max_lon = validate_longitude( 'lomax', lomax )

		if min_lat >= max_lat:
			raise ValueError( 'lamin must be less than lamax.' )

		if min_lon >= max_lon:
			raise ValueError( 'lomin must be less than lomax.' )

		return min_lat, min_lon, max_lat, max_lon

	except Exception as exc:
		raise
