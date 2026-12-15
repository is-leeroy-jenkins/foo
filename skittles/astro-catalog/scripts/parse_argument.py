"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                parse_argument.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='parse_argument.py' company='Terry D. Eppler'>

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
    parse_argument.py — AstroCatalog skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import re
from typing import Any, Dict, Optional, Pattern, List, Tuple

def parse_argument( argument_string: str ) -> Dict[ str, Any ]:
	"""Parse provider argument text.

	Purpose:
	    Split text on commas and newlines, trim tokens, split each key/value pair on its first
	    equals sign, and use an empty value for bare keys.

	Args:
	    argument_string (str): Provider option text; blank text returns an empty dictionary.

	Returns:
	    Dict[str, Any]: Parsed option names mapped to string values.
	"""
	params: Dict[ str, Any ] = { }

	if not argument_string or not argument_string.strip( ):
		return params

	raw_items = re.split( r'[\n,]+', argument_string )
	items = [ item.strip( ) for item in raw_items if item and item.strip( ) ]

	for item in items:
		if '=' in item:
			k, v = item.split( '=', 1 )
			params[ k.strip( ) ] = v.strip( )
		else:
			params[ item ] = ''

	return params
