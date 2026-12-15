"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                validate_feed.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='validate_feed.py' company='Terry D. Eppler'>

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
    validate_feed.py — USGSEarthquakes skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations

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

def validate_feed( feed: str ) -> str:
	"""Validate a predefined feed filename.

	Purpose:
	    Accept only the predefined combinations of magnitude/category prefix and hour, day,
	    week, or month periods.

	Args:
	    feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
	        period hour, day, week, or month.

	Returns:
	    str: Original accepted feed filename.

	Raises:
	    Exception: Raised when the supplied value is missing, invalid, or outside the accepted
	        constraints.
	"""
	try:
		throw_if( 'feed', feed )

		value = feed
		allowed = { 'all_hour.geojson', 'all_day.geojson', 'all_week.geojson',
				'all_month.geojson', 'significant_hour.geojson', 'significant_day.geojson',
				'significant_week.geojson', 'significant_month.geojson', '4.5_hour.geojson',
				'4.5_day.geojson', '4.5_week.geojson', '4.5_month.geojson', '2.5_hour.geojson',
				'2.5_day.geojson', '2.5_week.geojson', '2.5_month.geojson', '1.0_hour.geojson',
				'1.0_day.geojson', '1.0_week.geojson', '1.0_month.geojson' }

		if value not in allowed:
			raise ValueError( f'Unsupported USGS earthquake feed: {value}' )

		return value

	except Exception as e:
		raise
