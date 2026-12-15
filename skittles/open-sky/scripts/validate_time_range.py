"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_time_range.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_time_range.py' company='Terry D. Eppler'>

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
    validate_time_range.py — OpenSky skill tool.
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

def validate_time_range( begin: int, end: int ) -> Tuple[ int, int ]:
	"""Validate a flight query interval.

	Purpose:
	    Validate both epoch values and require begin strictly less than end.

	Args:
	    begin (int): Nonnegative Unix epoch seconds at the beginning of the interval; booleans
	        are rejected.
	    end (int): Nonnegative Unix epoch seconds strictly greater than begin; booleans are
	        rejected.

	Returns:
	    Tuple[int, int]: Original accepted beginning and ending epoch seconds.

	Raises:
	    Exception: Raised when the supplied value fails validation.
	"""

	def validate_epoch( name: str, value: Any ) -> int:
		"""Validate a Unix epoch argument.

		Purpose:
		    Require a nonnegative integer, excluding booleans.

		Args:
		    name (str): Nonblank argument label used in validation messages.
		    value (Any): Nonnegative Unix epoch seconds.

		Returns:
		    int: Original accepted epoch value.

		Raises:
		    Exception: Raised when the supplied value fails validation.
		"""
		try:
			throw_if( 'name', name )


			throw_if( name, value )

			if type( value ) is not int or value < 0:
				raise ValueError( f'{name} must be greater than or equal to 0.' )

			return value

		except Exception as exc:
			raise

	try:
		start = validate_epoch( 'begin', begin )
		stop = validate_epoch( 'end', end )

		if start >= stop:
			raise ValueError( 'begin must be less than end.' )

		return start, stop

	except Exception as exc:
		raise
