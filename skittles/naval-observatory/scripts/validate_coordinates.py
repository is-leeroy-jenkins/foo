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
    validate_coordinates.py — NavalObservatory skill tool.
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

def validate_coordinates( latitude: float, longitude: float ) -> tuple[ float, float ]:
	"""Validate geographic coordinates.

	Purpose:
	    Check that latitude and longitude are finite and within their respective geographic
	    bounds.

	Args:
	    latitude (float): Finite latitude in decimal degrees, from -90 through 90.
	    longitude (float): Finite longitude in decimal degrees, from -180 through 180.

	Returns:
	    tuple[float, float]: Original latitude and longitude values in that order.

	Raises:
	    Exception: Raised when either coordinate is missing, nonfinite, or outside its geographic
	        bounds.
	"""
	try:
		throw_if( 'latitude', latitude )
		throw_if( 'longitude', longitude )
		lat = latitude
		lon = longitude
		if not math.isfinite( lat ) or not -90.0 <= lat <= 90.0:
			raise ValueError( 'Latitude must be between -90 and 90 and finite.' )
		if not math.isfinite( lon ) or not -180.0 <= lon <= 180.0:
			raise ValueError( 'Longitude must be between -180 and 180 and finite.' )
		return lat, lon
	except Exception as e:
		raise
