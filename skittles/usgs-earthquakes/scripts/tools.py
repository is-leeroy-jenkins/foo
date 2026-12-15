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
from .fetchers import USGSEarthquakes


def usgs_earthquakes_fetch_feed( feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve a predefined earthquake feed.
	
	Purpose:
	   Validate the feed filename, request the summary feed, require a successful GeoJSON
	   object with a features list, and package the result.
	
	Args:
	   feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
	       period hour, day, week, or month. Defaults to 'all_day.geojson'.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, feed, URL, parameters, title, generation timestamp, count,
	       bounding box, summary, shaped rows, and raw GeoJSON.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSEarthquakes( )
	return provider.fetch_feed( feed=feed, time=time )


def usgs_earthquakes_fetch_search( start_date: str, end_date: str, min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str='earthquake', latitude: float | None=None, longitude: float | None=None, max_radius_km: float | None=None, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Search USGS earthquake events.
	
	Purpose:
	   Parse and compare date bounds, validate magnitude and ordering filters, require paired
	   radial coordinates when supplied, request GeoJSON, and package its features.
	
	Args:
	   start_date (str): Nonblank ISO 8601 start date or datetime.
	   end_date (str): Nonblank ISO 8601 end date or datetime, not earlier than start_date;
	       both dates must consistently include or omit timezone information.
	   min_magnitude (float): Finite minimum magnitude from 0 through 10. Defaults to 1.0.
	   max_magnitude (float): Finite maximum magnitude from 0 through 10, at least
	       min_magnitude. Defaults to 10.0.
	   limit (int): Requested event count from 1 through 20000. Defaults to 25.
	   order_by (str): time, time-asc, magnitude, or magnitude-asc. Defaults to 'time'.
	   event_type (str): Nonblank event type passed to USGS. Defaults to 'earthquake'.
	   latitude (float | None): Finite radial-search latitude from -90 through 90 degrees;
	       supply with longitude. Defaults to None.
	   longitude (float | None): Finite radial-search longitude from -180 through 180 degrees;
	       supply with latitude. Defaults to None.
	   max_radius_km (float | None): Finite radial-search radius from 0 through 20001.6 km;
	       requires both coordinates. Defaults to None.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, feed, URL, parameters, title, generation timestamp, count,
	       bounding box, summary, shaped rows, and raw GeoJSON.
	
	Raises:
	   Error: Raised when validation, retrieval, or response processing fails.
	"""
	provider = USGSEarthquakes( )
	return provider.fetch_search( start_date=start_date, end_date=end_date, min_magnitude=min_magnitude, max_magnitude=max_magnitude, limit=limit, order_by=order_by, event_type=event_type, latitude=latitude, longitude=longitude, max_radius_km=max_radius_km, time=time )

TOOL_SCHEMAS = [
    {
        "name": "usgs_earthquakes_fetch_feed",
        "description": "Retrieve a predefined earthquake feed.",
        "parameters": {
            "type": "object",
            "properties": {
                "feed": {
                    "type": "string",
                    "description": "GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and"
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
        "name": "usgs_earthquakes_fetch_search",
        "description": "Search USGS earthquake events.",
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Nonblank ISO 8601 start date or datetime."
                },
                "end_date": {
                    "type": "string",
                    "description": "Nonblank ISO 8601 end date or datetime, not earlier than start_date;"
                },
                "min_magnitude": {
                    "type": "number",
                    "description": "Finite minimum magnitude from 0 through 10. Defaults to 1.0."
                },
                "max_magnitude": {
                    "type": "number",
                    "description": "Finite maximum magnitude from 0 through 10, at least"
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested event count from 1 through 20000. Defaults to 25."
                },
                "order_by": {
                    "type": "string",
                    "description": "time, time-asc, magnitude, or magnitude-asc. Defaults to 'time'."
                },
                "event_type": {
                    "type": "string",
                    "description": "Nonblank event type passed to USGS. Defaults to 'earthquake'."
                },
                "latitude": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite radial-search latitude from -90 through 90 degrees;"
                },
                "longitude": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite radial-search longitude from -180 through 180 degrees;"
                },
                "max_radius_km": {
                    "anyOf": [
                        {
                            "type": "number"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "description": "Finite radial-search radius from 0 through 20001.6 km;"
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "start_date",
                "end_date"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'usgs_earthquakes_fetch_feed': usgs_earthquakes_fetch_feed,
	'usgs_earthquakes_fetch_search': usgs_earthquakes_fetch_search,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'usgs_earthquakes_fetch_feed', 'usgs_earthquakes_fetch_search' ]
