"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_parameter_code.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_parameter_code.py' company='Terry D. Eppler'>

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
    validate_parameter_code.py — USGSWaterData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import re
from typing import Any, Dict, Optional, Pattern, List, Tuple

def validate_parameter_code( parameter_code: str ) -> str:
	"""Validate an optional parameter code.

	Purpose:
	    Accept a blank value or a truthy string matching exactly five digits; return the
	    original value.

	Args:
	    parameter_code (str): Optional five-digit USGS parameter code.

	Returns:
	    str: Original accepted parameter code.

	Raises:
	    Exception: Raised when a nonblank code does not match the required format.
	"""
	try:
		value = parameter_code

		if value and not re.fullmatch( r'\d{5}', value ):
			raise ValueError( 'parameter_code must be a 5-digit USGS parameter code.' )

		return value

	except Exception as e:
		raise
