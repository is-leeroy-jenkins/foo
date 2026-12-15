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
from .fetchers import Congress


def us_congress_fetch_congresses( limit: int=20, offset: int=0, time: int=20 ) -> (Dict[ str, Any ] | None):
	"""Retrieve Congress records.
	
	Purpose:
	   Build the us-congress endpoint with common list parameters and descending update-date
	   sorting.
	
	Args:
	   limit (int): Requested record count from 1 through 250. Defaults to 20.
	   offset (int): Nonnegative result offset. Defaults to 0.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_congresses( limit=limit, offset=offset, time=time )


def us_congress_fetch_bills( congress: int, bill_type: str='', offset: int=0, limit: int=20, sort: str='updateDate+desc', from_date_time: str='', to_date_time: str='', time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve bills for a Congress.
	
	Purpose:
	   Build the Congress-specific bill endpoint, optionally restrict bill type, and attach
	   paging, sort, and nonblank update-date-time filters.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
	       Defaults to an empty string for all types.
	   offset (int): Nonnegative result offset. Defaults to 0.
	   limit (int): Requested record count from 1 through 250. Defaults to 20.
	   sort (str): Nonblank provider sort expression. Defaults to 'updateDate+desc'.
	   from_date_time (str): Optional lower update-date-time filter passed to the provider.
	       Defaults to an empty string.
	   to_date_time (str): Optional upper update-date-time filter passed to the provider.
	       Defaults to an empty string.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_bills( congress=congress, bill_type=bill_type, offset=offset, limit=limit, sort=sort, from_date_time=from_date_time, to_date_time=to_date_time, time=time )


def us_congress_fetch_bill( congress: int, bill_type: str, bill_number: int, time: int=20 ) -> ( Dict[ str, Any ] | None):
	"""Retrieve an individual bill.
	
	Purpose:
	   Validate the bill type and construct the endpoint for the supplied Congress and bill
	   number.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   bill_type (str): Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres.
	   bill_number (int): Bill or resolution number.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_bill( congress=congress, bill_type=bill_type, bill_number=bill_number, time=time )


def us_congress_fetch_laws( congress: int, law_type: str='', offset: int=0, limit: int=20, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve laws for a Congress.
	
	Purpose:
	   Build the law collection endpoint, optionally restrict law type, and attach common list
	   parameters.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   law_type (str): Law type: pub or priv. Defaults to an empty string for all types.
	   offset (int): Nonnegative result offset. Defaults to 0.
	   limit (int): Requested record count from 1 through 250. Defaults to 20.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_laws( congress=congress, law_type=law_type, offset=offset, limit=limit, time=time )


def us_congress_fetch_law( congress: int, law_type: str, law_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an individual law.
	
	Purpose:
	   Validate the law type and construct the endpoint for the supplied Congress and law
	   number.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   law_type (str): Law type: pub or priv.
	   law_number (int): Law number.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_law( congress=congress, law_type=law_type, law_number=law_number, time=time )


def us_congress_fetch_reports( congress: int, report_type: str='', offset: int=0, limit: int=20, conference: bool=False, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve committee reports for a Congress.
	
	Purpose:
	   Build the committee-report collection endpoint, optionally restrict report type, and
	   attach paging and conference filters.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   report_type (str): Report type: hrpt, srpt, or erpt. Defaults to an empty string for all
	       types.
	   offset (int): Nonnegative result offset. Defaults to 0.
	   limit (int): Requested record count from 1 through 250. Defaults to 20.
	   conference (bool): Conference-report filter. Defaults to False.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_reports( congress=congress, report_type=report_type, offset=offset, limit=limit, conference=conference, time=time )


def us_congress_fetch_report( congress: int, report_type: str, report_number: int, time: int=20 ) -> Dict[ str, Any ] | None:
	"""Retrieve an individual committee report.
	
	Purpose:
	   Validate report type and construct the endpoint for the supplied Congress and report
	   number.
	
	Args:
	   congress (int): Congress number used in the endpoint path.
	   report_type (str): Report type: hrpt, srpt, or erpt.
	   report_number (int): Committee report number.
	   time (int): HTTP request timeout in seconds. Defaults to 20.
	
	Returns:
	   Dict[str, Any]: Mode, endpoint URL, submitted parameters (excluding the API key), and
	       decoded provider data.
	
	Raises:
	   Error: Raised when argument validation, provider retrieval, or response processing
	       fails.
	"""
	provider = Congress( )
	return provider.fetch_report( congress=congress, report_type=report_type, report_number=report_number, time=time )

TOOL_SCHEMAS = [
    {
        "name": "us_congress_fetch_congresses",
        "description": "Retrieve Congress records.",
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Requested record count from 1 through 250. Defaults to 20."
                },
                "offset": {
                    "type": "integer",
                    "description": "Nonnegative result offset. Defaults to 0."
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
        "name": "us_congress_fetch_bills",
        "description": "Retrieve bills for a Congress.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "bill_type": {
                    "type": "string",
                    "description": "Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres."
                },
                "offset": {
                    "type": "integer",
                    "description": "Nonnegative result offset. Defaults to 0."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested record count from 1 through 250. Defaults to 20."
                },
                "sort": {
                    "type": "string",
                    "description": "Nonblank provider sort expression. Defaults to 'updateDate+desc'."
                },
                "from_date_time": {
                    "type": "string",
                    "description": "Optional lower update-date-time filter passed to the provider."
                },
                "to_date_time": {
                    "type": "string",
                    "description": "Optional upper update-date-time filter passed to the provider."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_congress_fetch_bill",
        "description": "Retrieve an individual bill.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "bill_type": {
                    "type": "string",
                    "description": "Bill type: hr, s, hjres, sjres, hconres, sconres, hres, or sres."
                },
                "bill_number": {
                    "type": "integer",
                    "description": "Bill or resolution number."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress",
                "bill_type",
                "bill_number"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_congress_fetch_laws",
        "description": "Retrieve laws for a Congress.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "law_type": {
                    "type": "string",
                    "description": "Law type: pub or priv. Defaults to an empty string for all types."
                },
                "offset": {
                    "type": "integer",
                    "description": "Nonnegative result offset. Defaults to 0."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested record count from 1 through 250. Defaults to 20."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_congress_fetch_law",
        "description": "Retrieve an individual law.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "law_type": {
                    "type": "string",
                    "description": "Law type: pub or priv."
                },
                "law_number": {
                    "type": "integer",
                    "description": "Law number."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress",
                "law_type",
                "law_number"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_congress_fetch_reports",
        "description": "Retrieve committee reports for a Congress.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "report_type": {
                    "type": "string",
                    "description": "Report type: hrpt, srpt, or erpt. Defaults to an empty string for all"
                },
                "offset": {
                    "type": "integer",
                    "description": "Nonnegative result offset. Defaults to 0."
                },
                "limit": {
                    "type": "integer",
                    "description": "Requested record count from 1 through 250. Defaults to 20."
                },
                "conference": {
                    "type": "boolean",
                    "description": "Conference-report filter. Defaults to False."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress"
            ],
            "additionalProperties": False
        }
    },
    {
        "name": "us_congress_fetch_report",
        "description": "Retrieve an individual committee report.",
        "parameters": {
            "type": "object",
            "properties": {
                "congress": {
                    "type": "integer",
                    "description": "Congress number used in the endpoint path."
                },
                "report_type": {
                    "type": "string",
                    "description": "Report type: hrpt, srpt, or erpt."
                },
                "report_number": {
                    "type": "integer",
                    "description": "Committee report number."
                },
                "time": {
                    "type": "integer",
                    "description": "HTTP request timeout in seconds. Defaults to 20."
                }
            },
            "required": [
                "congress",
                "report_type",
                "report_number"
            ],
            "additionalProperties": False
        }
    }
]

TOOLS = {
	'us_congress_fetch_congresses': us_congress_fetch_congresses,
	'us_congress_fetch_bills': us_congress_fetch_bills,
	'us_congress_fetch_bill': us_congress_fetch_bill,
	'us_congress_fetch_laws': us_congress_fetch_laws,
	'us_congress_fetch_law': us_congress_fetch_law,
	'us_congress_fetch_reports': us_congress_fetch_reports,
	'us_congress_fetch_report': us_congress_fetch_report,
}

__all__ = [ 'TOOLS', 'TOOL_SCHEMAS', 'us_congress_fetch_congresses', 'us_congress_fetch_bills', 'us_congress_fetch_bill', 'us_congress_fetch_laws', 'us_congress_fetch_law', 'us_congress_fetch_reports', 'us_congress_fetch_report' ]
