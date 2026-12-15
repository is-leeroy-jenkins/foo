'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                tools.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="tools.py" company="Terry D. Eppler">

	     tools.py
	     Copyright ©  2025 Terry Eppler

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
    tools.py
  </summary>
  ******************************************************************************************
  '''

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from .fetchers import USGSWaterData


def usgs_water_data_fetch_monitoring_locations( monitoring_location_id: str='', state_code: str='', county_code: str='', site_type: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve monitoring locations.
	
	Purpose:
	   Request the monitoring-locations collection using optional geographic and site filters,
	   extract records, and shape location metadata.
	
	Args:
	   monitoring_location_id (str): Optional monitoring location identifier. Defaults to an
	       empty string.
	   state_code (str): Optional state code. Defaults to an empty string.
	   county_code (str): Optional county code. Defaults to an empty string.
	   site_type (str): Optional site type. Defaults to an empty string.
	   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
	       rows, and raw provider payload.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSWaterData( )
	return provider.fetch_monitoring_locations( monitoring_location_id=monitoring_location_id, state_code=state_code, county_code=county_code, site_type=site_type, limit=limit, time=time )


def usgs_water_data_fetch_time_series_metadata( monitoring_location_id: str='', parameter_code: str = '', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve time-series metadata.
	
	Purpose:
	   Request the time-series-metadata collection using a required monitoring location
	   identifier, optional parameter code and validated limit, then shape time-series metadata
	   records.
	
	Args:
	   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
	       string; required for time-series metadata and latest-value modes.
	   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
	       string.
	   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
	       rows, and raw provider payload.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSWaterData( )
	return provider.fetch_time_series_metadata( monitoring_location_id=monitoring_location_id, parameter_code=parameter_code, limit=limit, time=time )


def usgs_water_data_fetch_latest_continuous( monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve latest continuous observations.
	
	Purpose:
	   Request the latest-continuous collection using a required monitoring location
	   identifier, optional parameter code and validated limit, then shape latest observation
	   records.
	
	Args:
	   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
	       string; required for time-series metadata and latest-value modes.
	   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
	       string.
	   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
	       rows, and raw provider payload.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSWaterData( )
	return provider.fetch_latest_continuous( monitoring_location_id=monitoring_location_id, parameter_code=parameter_code, limit=limit, time=time )


def usgs_water_data_fetch_latest_daily( monitoring_location_id: str='', parameter_code: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve latest daily observations.
	
	Purpose:
	   Request the latest-daily collection using a required monitoring location identifier,
	   optional parameter code and validated limit, then shape latest observation records.
	
	Args:
	   monitoring_location_id (str): Monitoring location identifier. Defaults to an empty
	       string; required for time-series metadata and latest-value modes.
	   parameter_code (str): Optional five-digit USGS parameter code. Defaults to an empty
	       string.
	   limit (int): Requested row limit from 1 through 10000. Defaults to 25.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters, first-row summary, shaped
	       rows, and raw provider payload.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSWaterData( )
	return provider.fetch_latest_daily( monitoring_location_id=monitoring_location_id, parameter_code=parameter_code, limit=limit, time=time )

TOOL_SCHEMAS = [
    {
        "name": "usgs_water_data_fetch_monitoring_locations",
        "description": "Retrieve monitoring locations.",
        "parameters": {
            "type": "object",
            "properties": {
                "monitoring_location_id": {
                    "type": "string",
                    "description": "Optional monitoring location identifier. Defaults to an"
                },
                "state_code": {
                    "type": "string",
                    "description": "Optional state code. Defaults to an empty string."
                },
                "county_code": {
                    "type": "string",
                    "description": "Optional county code. Defaults to an empty string."
                },
                "site_type": {
                    "type": "string",
                    "description": "Optional site type. Defaults to an empty string."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested row limit from 1 through 10000. Defaults to 25."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "usgs_water_data_fetch_time_series_metadata",
        "description": "Retrieve time-series metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "monitoring_location_id": {
                    "type": "string",
                    "description": "Monitoring location identifier. Defaults to an empty"
                },
                "parameter_code": {
                    "type": "string",
                    "description": "Optional five-digit USGS parameter code. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested row limit from 1 through 10000. Defaults to 25."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "usgs_water_data_fetch_latest_continuous",
        "description": "Retrieve latest continuous observations.",
        "parameters": {
            "type": "object",
            "properties": {
                "monitoring_location_id": {
                    "type": "string",
                    "description": "Monitoring location identifier. Defaults to an empty"
                },
                "parameter_code": {
                    "type": "string",
                    "description": "Optional five-digit USGS parameter code. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested row limit from 1 through 10000. Defaults to 25."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "name": "usgs_water_data_fetch_latest_daily",
        "description": "Retrieve latest daily observations.",
        "parameters": {
            "type": "object",
            "properties": {
                "monitoring_location_id": {
                    "type": "string",
                    "description": "Monitoring location identifier. Defaults to an empty"
                },
                "parameter_code": {
                    "type": "string",
                    "description": "Optional five-digit USGS parameter code. Defaults to an empty"
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested row limit from 1 through 10000. Defaults to 25."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'usgs_water_data_fetch_monitoring_locations': usgs_water_data_fetch_monitoring_locations,
	'usgs_water_data_fetch_time_series_metadata': usgs_water_data_fetch_time_series_metadata,
	'usgs_water_data_fetch_latest_continuous': usgs_water_data_fetch_latest_continuous,
	'usgs_water_data_fetch_latest_daily': usgs_water_data_fetch_latest_daily,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'usgs_water_data_fetch_monitoring_locations', 'usgs_water_data_fetch_time_series_metadata', 'usgs_water_data_fetch_latest_continuous', 'usgs_water_data_fetch_latest_daily' ]
