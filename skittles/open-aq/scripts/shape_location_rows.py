"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_location_rows.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_location_rows.py' company='Terry D. Eppler'>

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
    shape_location_rows.py — OpenAQ skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_location_rows( payload: Any ) -> List[ Dict[ str, Any ] ]:
	"""Shape monitoring location records.

	Purpose:
	    Extract location identifiers, names, locality, timezone, country, provider or owner,
	    parameter metadata, coordinates and date bounds.

	Args:
	    payload (Any): Decoded provider response.

	Returns:
	    List[Dict[str, Any]]: Display-oriented monitoring location rows.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""

	def coalesce_results( payload: Any ) -> List[ Dict[ str, Any ] ]:
		"""Extract OpenAQ result objects.

		Purpose:
		    Filter a list payload or a dictionary's results list to dictionaries; return an empty
		    list for other input.

		Args:
		    payload (Any): Decoded provider response.

		Returns:
		    List[Dict[str, Any]]: Extracted result dictionaries.

		Raises:
		    Exception: Raised when validation, retrieval, or response processing fails.
		"""
		try:
			if payload is None:
				return [ ]

			if isinstance( payload, list ):
				return [ item for item in payload if isinstance( item, dict ) ]

			if not isinstance( payload, dict ):
				return [ ]

			results = payload.get( 'results', [ ] )

			if isinstance( results, list ):
				return [ item for item in results if isinstance( item, dict ) ]

			return [ ]

		except Exception as e:
			raise

	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in coalesce_results( payload ):
			coordinates = item.get( 'coordinates', { } ) or { }
			country = item.get( 'country', { } ) or { }
			provider = item.get( 'provider', { } ) or item.get( 'owner', { } ) or { }
			parameters = item.get( 'parameters', [ ] ) or [ ]

			latitude = (
					coordinates.get( 'latitude', None ) if isinstance( coordinates, dict )
					else None)
			longitude = (
					coordinates.get( 'longitude', None ) if isinstance( coordinates,
						dict ) else None)

			rows.append( { 'Location Id': item.get( 'id', '' ), 'Name': item.get( 'name', '' ),
					'Locality': item.get( 'locality', '' ),
					'Timezone': item.get( 'timezone', '' ), 'Country': (
							country.get( 'name', '' ) if isinstance( country, dict ) else
							country),
					'Country Code': (
							country.get( 'code', '' ) if isinstance( country, dict ) else ''),
					'Provider': (
							provider.get( 'name', '' ) if isinstance( provider, dict ) else
							provider),
					'Parameter Count': (
							len( parameters ) if isinstance( parameters, list ) else 0),
					'First Parameter': (parameters[
						0 ].get( 'name', '' ) if isinstance( parameters, list ) and parameters
					                             and isinstance(
						parameters[ 0 ], dict ) else ''), 'Latitude': latitude,
					'Longitude': longitude, 'First Datetime': item.get( 'datetimeFirst', '' ),
					'Last Datetime': item.get( 'datetimeLast', '' ) } )

		return rows

	except Exception as e:
		raise
