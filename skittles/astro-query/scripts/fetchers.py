'''
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetchers.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file="fetchers.py" company="Terry D. Eppler">

	     fetchers.py
	     Copyright ©  2022  Terry Eppler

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
    fetchers.py
  </summary>
  ******************************************************************************************
'''
from __future__ import annotations


from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astroquery.simbad import Simbad

if __package__:
	from . import config as cfg
	from .boogr import Error, Logger
	from .core import Result
else:
	import config as cfg
	from boogr import Error, Logger
	from core import Result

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

class Fetcher:
	"""Shared retrieval contract and request state.

	Purpose:
	    Defines the common instance state for Foo retrieval adapters. Subclasses implement the fetch operation and determine the concrete result format.

	Attributes:
	    timeout (Optional[int]): Request timeout in seconds.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    response (Optional[Response]): Latest HTTP response.
	    url (Optional[str]): Latest resource URL.
	    result (Optional[Result]): Base retrieval result; concrete adapters may use other formats.
	    query (Optional[str]): Latest search or provider query.
	"""
	timeout: Optional[ int ]
	headers: Optional[ Dict[ str, Any ] ]
	response: Optional[ Response ]
	url: Optional[ str ]
	result: Optional[ Result ]
	query: Optional[ str ]
	
	def __init__( self ) -> None:
		"""Initialize shared retrieval state.

		Purpose:
		    Set timeout, headers, response, URL, result, and query to None without issuing a request.

		Returns:
		    None: Initializes instance state.
		"""
		self.timeout = None
		self.headers = None
		self.response = None
		self.url = None
		self.result = None
		self.query = None
	
	def __dir__( self ) -> list[ str ]:
		"""Return exposed base member names.

		Purpose:
		    Provide the explicit member list used by dir() for the base retrieval adapter.

		Returns:
		    list[str]: Timeout, headers, response, URL, result, query, and fetch member names.
		"""
		return [ 'timeout', 'headers', 'response', 'url', 'result', 'query', 'fetch' ]
	
	def fetch( self, query: str, url: str, time: int=10 ) -> Result | None:
		"""Define the subclass retrieval contract.

		Purpose:
		    Provide the base method signature for retrieval adapters. This implementation always raises NotImplementedError and issues no request.

		Args:
		    query (str): Search text or provider query.
		    url (str): Target resource URL.
		    time (int): Requested timeout in seconds. Defaults to 10.

		Returns:
		    Result | None: Declared subclass result contract; the base method never returns.

		Raises:
		    NotImplementedError: Always raised because subclasses must implement retrieval.
		"""
		raise NotImplementedError( 'Must be implemented by a subclass.' )

class AstroQuery( Fetcher ):
	"""SIMBAD object and region retrieval adapter.

	Purpose:
	    Use Astroquery Simbad to retrieve object records, alternate identifiers, and sky regions,
	    converting returned Astropy table cells to strings.

	Attributes:
	    url (Optional[str]): Reserved URL state, initialized to None.
	    radius (Optional[float]): Latest search radius.
	    name (Optional[str]): Astronomical object name.
	    right_ascension (Optional[str]): Latest right ascension value.
	    declination (Optional[str]): Latest declination value.
	    params (Optional[Dict[str, Any]]): Reserved parameter dictionary, initialized empty.
	    row_limit (Optional[int]): Requested SIMBAD row limit.
	    radius_unit (str): Angular unit used for region retrieval.
	    agents (Optional[str]): Configured HTTP user-agent.
	    headers (Optional[Dict[str, Any]]): Inherited HTTP header state consulted during
	        initialization.
	"""
	url: Optional[ str ]
	radius: Optional[ float ]
	name: Optional[ str ]
	declination: Optional[ str ]
	right_ascension: Optional[ str ]
	params: Optional[ Dict[ str, Any ] ]
	row_limit: Optional[ int ]
	radius_unit: str
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Initialize object and coordinate placeholders, a row limit of 100, degree radius units,
		    and configured user-agent state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.url = None
		self.radius = None
		self.name = None
		self.right_ascension = None
		self.declination = None
		self.params = { }
		self.row_limit = 100
		self.radius_unit = 'deg'
		self.headers = { }
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'headers', 'row_limit', 'object_search', 'object_ids', 'region_search', 'fetch', ]
	
	def table_to_records( self, table: Table | None ) -> List[ Dict[ str, Any ] ]:
		"""Convert an Astropy table to text records.

		Purpose:
		    Convert each cell to a string, substituting an empty string for individual conversion
		    failures; return no records for None.

		Args:
		    table (Table | None): Astropy table or None.

		Returns:
		    List[Dict[str, Any]]: Row dictionaries containing string values.

		Raises:
		    Error: Raised when table-level conversion fails.
		"""
		try:
			if table is None:
				return [ ]
			
			records: List[ Dict[ str, Any ] ] = [ ]
			for row in table:
				record: Dict[ str, Any ] = { }
				for col in table.colnames:
					try:
						value = row[ col ]
						record[ str( col ) ] = str( value )
					except Exception:
						record[ str( col ) ] = ''
				records.append( record )
			
			return records
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroQuery'
			exception.method = 'table_to_records( self, table: Table | None ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception
	
	def object_search( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
		"""Retrieve SIMBAD object records.

		Purpose:
		    Set the SIMBAD row limit, query the named object, and convert the result table to text
		    records.

		Args:
		    name (str): Nonblank object name.
		    row_limit (int): SIMBAD row limit. Defaults to 100.

		Returns:
		    Dict[str, Any]: Mode, object query, row limit, column names, and string-valued row
		        dictionaries; empty columns and rows if no table is returned.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'name', name )
			self.name = name
			throw_if( 'row_limit', row_limit )
			self.row_limit = row_limit			
			simbad = Simbad( )
			simbad.ROW_LIMIT = self.row_limit
			result_table = simbad.query_object( self.name )
			
			return { 'mode': 'object_search', 'query': self.name, 'row_limit': self.row_limit,
					'columns': list( result_table.colnames ) if result_table is not None else [ ],
					'rows': self.table_to_records( result_table ), }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroQuery'
			exception.method = 'object_search( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def object_ids( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None:
		"""Retrieve alternate SIMBAD identifiers.

		Purpose:
		    Set the SIMBAD row limit, query identifiers for the named object, and convert the result
		    table to text records.

		Args:
		    name (str): Nonblank object name.
		    row_limit (int): SIMBAD row limit. Defaults to 100.

		Returns:
		    Dict[str, Any]: Mode, object query, row limit, column names, and string-valued row
		        dictionaries; empty columns and rows if no table is returned.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'name', name )
			self.name = name
			throw_if( 'row_limit', row_limit )
			self.row_limit = row_limit
			
			simbad = Simbad( )
			simbad.ROW_LIMIT = self.row_limit
			result_table = simbad.query_objectids( self.name )
			
			return { 'mode': 'object_ids', 'query': self.name, 'row_limit': self.row_limit,
					'columns': list( result_table.colnames ) if result_table is not None else [ ],
					'rows': self.table_to_records( result_table ), }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroQuery'
			exception.method = 'object_ids( self, name: str, row_limit: int=100 ) -> Dict[ str, Any ] | None'
			Logger( ).write( exception )
			raise exception
	
	def region_search( self, ra: str, dec: str, radius: float=0.5,
			radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None:
		"""Retrieve SIMBAD objects in a sky region.

		Purpose:
		    Construct a SkyCoord with hour-angle right ascension and degree declination, resolve the
		    radius unit, and query SIMBAD around the coordinate.

		Args:
		    ra (str): Nonblank right ascension interpreted as hour angle.
		    dec (str): Nonblank declination interpreted in degrees.
		    radius (float): Angular search radius. Defaults to 0.5.
		    radius_unit (str): deg, arcmin, or arcsec. Defaults to 'deg'.
		    row_limit (int): SIMBAD row limit. Defaults to 100.

		Returns:
		    Dict[str, Any]: Mode, coordinate values, radius, radius unit, row limit, column names,
		        and string-valued rows.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'ra', ra )
			self.right_ascension = ra
			throw_if( 'dec', dec )
			self.declination = dec
			throw_if( 'radius', radius )
			self.radius = radius
			throw_if( 'radius_unit', radius_unit )
			self.radius_unit = radius_unit
			throw_if( 'row_limit', row_limit )
			self.row_limit = row_limit
			
			unit_map = { 'deg': u.deg, 'arcmin': u.arcmin, 'arcsec': u.arcsec, }
			
			active_unit = unit_map[ self.radius_unit ]			
			coord = SkyCoord( ra=self.right_ascension, dec=self.declination, unit=(u.hourangle,
					u.deg) )
			
			simbad = Simbad( )
			simbad.ROW_LIMIT = self.row_limit
			result_table = simbad.query_region( coordinates=coord, radius=self.radius * active_unit)
			
			return { 'mode': 'region_search', 'ra': self.right_ascension, 'dec': self.declination,
					'radius': self.radius, 'radius_unit': self.radius_unit,
					'row_limit': self.row_limit,
					'columns': list( result_table.colnames ) if result_table is not None else [ ],
					'rows': self.table_to_records( result_table ), }
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroQuery'
			exception.method = "region_search( self, ra: str, dec: str, radius: float=0.5, radius_unit: str='deg',row_limit: int=100 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='object_search', query: str='', ra: str='',
			dec: str='', radius: float=0.5, radius_unit: str='deg',
			row_limit: int=100 ) -> Dict[ str, Any ] | None:
		"""Dispatch a SIMBAD retrieval operation.

		Purpose:
		    Normalize mode and select object_search, object_ids, or region_search.

		Args:
		    mode (str): object_search, object_ids, or region_search. Defaults to 'object_search';
		        blank selects the same mode.
		    query (str): Object name for object operations. Defaults to an empty string.
		    ra (str): Nonblank right ascension interpreted as hour angle. Defaults to an empty
		        string; required for region mode.
		    dec (str): Nonblank declination interpreted in degrees. Defaults to an empty string;
		        required for region mode.
		    radius (float): Angular search radius. Defaults to 0.5.
		    radius_unit (str): deg, arcmin, or arcsec. Defaults to 'deg'.
		    row_limit (int): SIMBAD row limit. Defaults to 100.

		Returns:
		    Dict[str, Any]: Query metadata, column names, and string-valued rows for the selected
		        operation.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			active_mode = (mode or 'object_search').strip( ).lower( )
			
			if active_mode == 'object_search':
				return self.object_search( name=query, row_limit=row_limit )
			
			if active_mode == 'object_ids':
				return self.object_ids( name=query, row_limit=row_limit )
			
			if active_mode == 'region_search':
				return self.region_search( ra=ra, dec=dec, radius=radius, radius_unit=radius_unit,
					row_limit=row_limit )
			
			raise ValueError( "Unsupported mode. Use 'object_search', 'object_ids', "
			                  "or 'region_search'." )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroQuery'
			exception.method = "fetch( self, mode: str='object_search', query: str='', ra: str='', dec: str='', radius: float=0.5, radius_unit: str='deg', row_limit: int=100 ) -> Dict[ str, Any ] | None"
			Logger( ).write( exception )
			raise exception
