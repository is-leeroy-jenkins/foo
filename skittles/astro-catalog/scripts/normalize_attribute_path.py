"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                normalize_attribute_path.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='normalize_attribute_path.py' company='Terry D. Eppler'>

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
    normalize_attribute_path.py — AstroCatalog skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def normalize_attribute_path( quantity: str='', attributes: str='' ) -> str:
	"""Assemble a legacy attribute path.

	Purpose:
	    Strip nonblank quantity and comma-separated attribute components and join them with
	    slashes.

	Args:
	    quantity (str): Optional quantity path component. Defaults to an empty string.
	    attributes (str): Optional comma-separated attribute components. Defaults to an empty
	        string.

	Returns:
	    str: Slash-separated path, or an empty string when no components are supplied.
	"""
	parts: list[ str ] = [ ]
	if quantity and quantity.strip( ):
		parts.append( quantity.strip( ) )

	if attributes and attributes.strip( ):
		attr_parts = [ a.strip( ) for a in attributes.split( ',' ) if a.strip( ) ]
		parts.extend( attr_parts )

	return '/'.join( parts )
