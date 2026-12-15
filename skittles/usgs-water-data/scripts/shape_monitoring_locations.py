"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_monitoring_locations.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_monitoring_locations.py' company='Terry D. Eppler'>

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
    shape_monitoring_locations.py — USGSWaterData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_monitoring_locations( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape monitoring location records.

	Purpose:
	    Read nested properties or the record itself, prefer geometry coordinates, and fall back
	    to alternate provider property names for location metadata.

	Args:
	    records (List[Dict[str, Any]]): Provider records, optionally containing nested
	        properties and geometry.

	Returns:
	    List[Dict[str, Any]]: Location ID, name, site type, state and county codes, latitude,
	        and longitude rows.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			properties = item.get( 'properties', { } ) or item
			geometry = item.get( 'geometry', { } ) or { }
			coordinates = geometry.get( 'coordinates', [ ] ) or [ ]

			longitude = coordinates[ 0 ] if len( coordinates ) > 0 else (
					properties.get( 'longitude', None ) or properties.get( 'dec_long_va',
				None ))
			latitude = coordinates[ 1 ] if len( coordinates ) > 1 else (
					properties.get( 'latitude', None ) or properties.get( 'dec_lat_va', None ))

			rows.append( { 'Monitoring Location ID': (
					properties.get( 'monitoring_location_id', None ) or properties.get(
				'monitoringLocationIdentifier', None ) or properties.get( 'site_no', '' )),
					'Name': (
							properties.get( 'monitoring_location_name', None ) or
							properties.get( 'monitoringLocationName', None ) or
							properties.get( 'station_nm', '' )),
					'Site Type': (
							properties.get( 'site_type', None ) or properties.get( 'siteType',
						None ) or properties.get( 'site_tp_cd', '' )),
					'State Code': (
							properties.get( 'state_code', None ) or properties.get(
						'stateCode', None ) or properties.get( 'state_cd', '' )),
					'County Code': (
							properties.get( 'county_code', None ) or properties.get(
						'countyCode', None ) or properties.get( 'county_cd', '' )),
					'Latitude': latitude, 'Longitude': longitude } )

		return rows

	except Exception as e:
		raise
