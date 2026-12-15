"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                epoch_millis_to_iso.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='epoch_millis_to_iso.py' company='Terry D. Eppler'>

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
    epoch_millis_to_iso.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import datetime as dt
from typing import Any, Dict, Optional, Pattern, List, Tuple

def epoch_millis_to_iso( value: Any ) -> str:
	"""Convert an epoch timestamp to UTC ISO text.

	Purpose:
	    Convert milliseconds since the Unix epoch to seconds and produce a timezone-aware UTC
	    ISO string; return an empty string on missing or invalid input.

	Args:
	    value (Any): Epoch milliseconds convertible to float, or None.

	Returns:
	    str: UTC ISO 8601 datetime or an empty string.
	"""
	try:
		if value is None:
			return ''

		return dt.datetime.fromtimestamp( float( value ) / 1000.0, tz=dt.timezone.utc
		).isoformat( )

	except Exception:
		return ''
