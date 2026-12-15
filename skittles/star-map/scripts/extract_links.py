"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                extract_links.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='extract_links.py' company='Terry D. Eppler'>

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
    extract_links.py — StarMap skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import re
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple

def extract_links( html: str, base_url: str ) -> Dict[ str, str ]:
	"""Extract image-format links from HTML.

	Purpose:
	    Match anchor elements labeled JPEG, PNG, GIF, BMP, or TIFF, resolve their references
	    against the base URL, and retain the last link for each lowercase format.

	Args:
	    html (str): Snapshot HTML; empty or non-string content returns no links.
	    base_url (str): Base URL for relative references.

	Returns:
	    Dict[str, str]: Image-format labels mapped to resolved URLs.

	Raises:
	    Exception: Raised when link extraction fails.
	"""
	try:
		links: Dict[ str, str ] = { }
		if not html or not isinstance( html, str ):
			return links

		pattern = re.compile( r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>\s*('
		                      r'jpeg|png|gif|bmp|tiff)\s*</a>', flags=re.IGNORECASE )

		for match in pattern.finditer( html ):
			href = match.group( 1 )
			label = match.group( 2 ).lower( )
			links[ label ] = urllib.parse.urljoin( base_url, href )

		return links

	except Exception as exc:
		raise
