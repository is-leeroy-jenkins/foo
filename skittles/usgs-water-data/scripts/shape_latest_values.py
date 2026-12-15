"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                shape_latest_values.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='shape_latest_values.py' company='Terry D. Eppler'>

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
    shape_latest_values.py — USGSWaterData skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
import time
from typing import Any, Dict, Optional, Pattern, List, Tuple

def shape_latest_values( records: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
	"""Shape latest observation records.

	Purpose:
	    Extract location, parameter, statistic, measured value, unit, time, and approval status
	    using alternate provider field names and truthiness-based fallbacks.

	Args:
	    records (List[Dict[str, Any]]): Provider records, optionally containing nested
	        properties and geometry.

	Returns:
	    List[Dict[str, Any]]: Display-oriented latest observation rows.

	Raises:
	    Exception: Raised when validation, retrieval, or response processing fails.
	"""
	try:
		rows: List[ Dict[ str, Any ] ] = [ ]

		for item in records or [ ]:
			properties = item.get( 'properties', { } ) or item

			rows.append( { 'Monitoring Location ID': (
					properties.get( 'monitoring_location_id', None ) or properties.get(
				'monitoringLocationIdentifier', None ) or properties.get( 'site_no', '' )),
					'Name': (
							properties.get( 'monitoring_location_name', None ) or
							properties.get( 'monitoringLocationName', None ) or
							properties.get( 'site_name', '' )),
					'Parameter Code': (
							properties.get( 'parameter_code', None ) or properties.get(
						'parameterCode', '' )),
					'Parameter Name': (
							properties.get( 'parameter_name', None ) or properties.get(
						'parameterName', '' )),
					'Statistic ID': (
							properties.get( 'statistic_id', None ) or properties.get(
						'statisticId', '' )),
					'Value': (
							properties.get( 'result_value', None ) or properties.get( 'value',
						None ) or properties.get( 'primary_value', '' )),
					'Unit': (
							properties.get( 'unit_of_measure', None ) or properties.get(
						'unitOfMeasure', '' )),
					'Time': (
							properties.get( 'time', None ) or properties.get( 'result_time',
						None ) or properties.get( 'resultTime', '' )),
					'Approval Status': (
							properties.get( 'approval_status', None ) or properties.get(
						'approvalStatus', '' )) } )

		return rows

	except Exception as e:
		raise
