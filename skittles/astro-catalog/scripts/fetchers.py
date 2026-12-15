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

import csv
import io
import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests
from requests import Response
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astroquery.simbad import Simbad
from astroquery.vizier import Vizier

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

class AstroCatalog( Fetcher ):
	"""SIMBAD and VizieR astronomical catalog adapter.

	Purpose:
	    Query named objects or ICRS coordinate regions through Astroquery, serialize Astropy
	    tables into row dictionaries, and optionally retain CSV or TSV representations.

	Attributes:
	    base_url (Optional[str]): Base service URL.
	    provider (str): Selected Astroquery provider; transient is mapped to VizieR.
	    catalog (str): VizieR catalog identifier or empty string.
	    route (str): Normalized object route or catalog region selector.
	    url (Optional[str]): Latest endpoint URL.
	    response (Optional[Response]): Latest HTTP response.
	    payload (Any): Latest raw Astroquery table or table collection.
	    result (Dict[str, Any]): Latest serialized catalog response.
	    client (Any): Active Simbad or Vizier client.
	    coordinates (Optional[SkyCoord]): ICRS SkyCoord for the current cone search.
	    search_radius (Optional[u.Quantity]): Astropy angular quantity in arcminutes.
	    format (Optional[str]): Requested output representation.
	    name (Optional[str]): Astronomical object name.
	    right_ascension (Optional[str]): Latest right ascension value.
	    declination (Optional[str]): Latest declination value.
	    radius (Optional[int]): Latest search radius.
	    params (Optional[Dict[str, Any]]): Latest provider request parameters.
	    headers (Optional[Dict[str, Any]]): HTTP request headers.
	    timeout (Optional[int]): Request timeout in seconds.
	    agents (Optional[str]): Configured HTTP user-agent.
	    mode (str): Selected retrieval operation.
	    quantity (str): Legacy quantity path supplied to fetch.
	    attributes (str): Legacy attribute path supplied to fetch.
	    arguments (str): Provider-specific argument string supplied to fetch.
	"""
	base_url: Optional[ str ]
	format: Optional[ str ]
	name: Optional[ str ]
	declination: Optional[ str ]
	right_ascension: Optional[ str ]
	radius: Optional[ int ]
	params: Optional[ Dict[ str, Any ] ]
	
	def __init__( self ) -> None:
		"""Initialize provider state.

		Purpose:
		    Initialize SIMBAD as the default provider, JSON output, a twenty-second timeout, and
		    empty catalog, client, coordinate, and response state.

		Returns:
		    None: Initializes instance state.
		"""
		super( ).__init__( )
		self.base_url = 'https://simbad.cds.unistra.fr'
		self.provider = 'simbad'
		self.catalog = ''
		self.route = ''
		self.url = self.base_url
		self.response = None
		self.payload = None
		self.result = { }
		self.client = None
		self.coordinates = None
		self.search_radius = None
		self.format = 'json'
		self.name = None
		self.right_ascension = None
		self.declination = None
		self.radius = None
		self.params = { }
		self.headers = { }
		self.timeout = 20
		self.agents = cfg.AGENTS
		
		if 'User-Agent' not in self.headers:
			self.headers[ 'User-Agent' ] = self.agents
		
		if 'Accept' not in self.headers:
			self.headers[ 'Accept' ] = 'application/json'
	
	def __dir__( self ) -> List[ str ]:
		"""Return exposed member names.

		Purpose:
		    Provide the explicit member list returned by dir().

		Returns:
		    List[str]: Ordered member names.
		"""
		return [ 'base_url', 'timeout', 'headers', 'provider', 'catalog',
				'route', 'format', 'name', 'right_ascension', 'declination', 'radius',
				'params', 'result', 'serialize_table', 'request',
				'fetch_object', 'cone_search', 'fetch' ]
	
	def normalize_attribute_path( self, quantity: str='', attributes: str='' ) -> str:
		"""Assemble a legacy attribute path.

		Purpose:
		    Strip nonblank quantity and comma-separated attribute components and join them with
		    slashes.

		Args:
		    quantity (str): Optional quantity path component. Defaults to an empty string.
		    attributes (str): Optional comma-separated attribute components. Defaults to an empty
		        string.

		Returns:
		    str: Slash-separated path, or an empty string when no components are supplied.
		"""
		parts: list[ str ] = [ ]
		if quantity and quantity.strip( ):
			parts.append( quantity.strip( ) )
		
		if attributes and attributes.strip( ):
			attr_parts = [ a.strip( ) for a in attributes.split( ',' ) if a.strip( ) ]
			parts.extend( attr_parts )
		
		return '/'.join( parts )
	
	def parse_argument( self, argument_string: str ) -> Dict[ str, Any ]:
		"""Parse provider argument text.

		Purpose:
		    Split text on commas and newlines, trim tokens, split each key/value pair on its first
		    equals sign, and use an empty value for bare keys.

		Args:
		    argument_string (str): Provider option text; blank text returns an empty dictionary.

		Returns:
		    Dict[str, Any]: Parsed option names mapped to string values.
		"""
		params: Dict[ str, Any ] = { }
		
		if not argument_string or not argument_string.strip( ):
			return params
		
		raw_items = re.split( r'[\n,]+', argument_string )
		items = [ item.strip( ) for item in raw_items if item and item.strip( ) ]
		
		for item in items:
			if '=' in item:
				k, v = item.split( '=', 1 )
				params[ k.strip( ) ] = v.strip( )
			else:
				params[ item ] = ''
		
		return params
	
	def serialize_table( self, table: Table, catalog: str ) -> Dict[ str, Any ]:
		"""Serialize an Astropy catalog table.

		Purpose:
		    Convert table rows to dictionaries, replace masked cells with None, unwrap NumPy
		    scalars, decode bytes as UTF-8, and stringify other unsupported cell values.

		Args:
		    table (Table): Astropy table to serialize.
		    catalog (str): Nonblank catalog label.

		Returns:
		    Dict[str, Any]: Catalog label, column names, serialized rows, and row count.

		Raises:
		    Error: Raised when validation or table serialization fails.
		"""
		try:
			throw_if( 'table', table )
			throw_if( 'catalog', catalog )
			rows: List[ Dict[ str, Any ] ] = [ ]
			for record in table:
				item: Dict[ str, Any ] = { }
				for column in table.colnames:
					value = record[ column ]
					if np.ma.is_masked( value ):
						item[ column ] = None
						continue
					if isinstance( value, np.generic ):
						value = value.item( )
					if isinstance( value, bytes ):
						value = value.decode( 'utf-8', errors='replace' )
					if isinstance( value, (str, int, float, bool) ) or value is None:
						item[ column ] = value
					else:
						item[ column ] = str( value )
				rows.append( item )
			return { 'catalog': catalog, 'columns': list( table.colnames ),
				'rows': rows, 'count': len( rows ) }
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroCatalog'
			exception.method = 'serialize_table( self, table: Table, catalog: str ) -> Dict[ str, Any ]'
			Logger( ).write( exception )
			raise exception

	def request( self, route: str, params: Dict[ str, Any ] | None=None, time: int=20 ) -> Any:
		"""Execute an astronomical catalog query.

		Purpose:
		    Select SIMBAD or VizieR (including the transient alias), resolve the object or cone
		    route, query Astroquery, serialize returned tables, and optionally produce delimited
		    text.

		Args:
		    route (str): Nonblank object route or the literal 'catalog' for a cone query.
		    params (Dict[str, Any] | None): Provider options; None uses an empty dictionary.
		        Supports format (json/csv/tsv), provider (simbad/vizier/transient), catalog
		        (required for VizieR), ra and dec (degrees, required for cones), radius (positive
		        arcminutes, default 2), and VizieR row_limit (default 50).
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
		        and formatted_tables for CSV or TSV output.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'route', route )

			throw_if( 'time', time )
			self.timeout = time
			self.route = route.strip( ).lstrip( '/' )
			self.params = params if params is not None else { }
			self.format = str( self.params.get( 'format', 'json' ) ).strip( ).lower( )
			if self.format not in ('json', 'csv', 'tsv'):
				raise ValueError( 'Unsupported AstroCatalog output format.' )
			self.catalog = str( self.params.get( 'catalog', '' ) ).strip( )
			self.provider = str( self.params.get( 'provider',
				'vizier' if self.catalog else 'simbad' ) ).strip( ).lower( )
			if self.provider == 'transient':
				self.provider = 'vizier'
			if self.provider not in ('simbad', 'vizier'):
				raise ValueError( 'provider must be simbad, vizier, or transient.' )
			if self.provider == 'vizier' and not self.catalog:
				raise ValueError( 'A VizieR catalog identifier is required.' )
			self.base_url = ('https://simbad.cds.unistra.fr'
				if self.provider == 'simbad' else 'https://vizier.cds.unistra.fr')
			self.url = self.base_url
			self.response = None
			is_region = self.route == 'catalog'
			if is_region:
				throw_if( 'ra', self.params.get( 'ra' ) )
				throw_if( 'dec', self.params.get( 'dec' ) )
				self.right_ascension = str( self.params[ 'ra' ] )
				self.declination = str( self.params[ 'dec' ] )
				self.radius = int( self.params.get( 'radius', 2 ) )
				if self.radius < 1:
					raise ValueError( 'radius must be positive.' )
				self.coordinates = SkyCoord(
					self.right_ascension, self.declination,
					unit=(u.deg, u.deg), frame='icrs' )
				self.search_radius = self.radius * u.arcmin
			else:
				self.name = urllib.parse.unquote( self.route )
				throw_if( 'name', self.name )
			if self.provider == 'simbad':
				self.client = Simbad( )
				self.client.timeout = self.timeout
				self.payload = (self.client.query_region(
					self.coordinates, radius=self.search_radius )
					if is_region else self.client.query_object( self.name ))
				raw_tables = ([ ('SIMBAD', self.payload) ]
					if self.payload is not None else [ ])
			else:
				self.client = Vizier( row_limit=int( self.params.get( 'row_limit', 50 ) ) )
				self.client.TIMEOUT = self.timeout
				self.payload = (self.client.query_region(
					self.coordinates, radius=self.search_radius, catalog=self.catalog )
					if is_region else self.client.query_object(
					self.name, catalog=self.catalog ))
				raw_tables = [(str( key ), table)
					for key, table in self.payload.items( )]
			tables = [self.serialize_table( table, name )
				for name, table in raw_tables]
			self.result = { 'provider': self.provider, 'catalog': self.catalog,
				'mode': 'cone_search' if is_region else 'object_query',
				'tables': tables, 'count': sum( item[ 'count' ] for item in tables ) }
			if self.format in ('csv', 'tsv'):
				formatted: List[ Dict[ str, str ] ] = [ ]
				for name, table in raw_tables:
					output = io.StringIO( )
					table.write( output, format='ascii.csv' if self.format == 'csv'
						else 'ascii.tab', overwrite=True )
					formatted.append( { 'catalog': name, 'data': output.getvalue( ) } )
				self.result[ 'formatted_tables' ] = formatted
			return self.result
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroCatalog'
			exception.method = 'request( self, route: str, params: Dict[ str, Any ] | None=None, time: int=20 ) -> Any'
			Logger( ).write( exception )
			raise exception

	def fetch_object( self, name: str, quantity: str='', attributes: str='', arguments: str='',
			data_format: str='json', time: int=20 ) -> Any:
		"""Query an astronomical object by name.

		Purpose:
		    Encode the object name, reject unsupported legacy quantity and attribute paths, parse
		    provider options, and delegate to request.

		Args:
		    name (str): Nonblank astronomical object name or identifier.
		    quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
		        string.
		    attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
		        rejected. Defaults to an empty string.
		    arguments (str): Comma- or newline-separated provider options, such as provider,
		        catalog, and row_limit. Defaults to an empty string.
		    data_format (str): json, csv, or tsv. Defaults to 'json'.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
		        and formatted_tables for CSV or TSV output.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'name', name )
			self.name = name
			throw_if( 'data_format', data_format )
			self.format = data_format
			if self.format not in ('json', 'csv', 'tsv'):
				raise ValueError( 'Unsupported AstroCatalog output format.' )
			route_parts = [ urllib.parse.quote( self.name, safe='' ) ]
			attr_path = self.normalize_attribute_path( quantity, attributes )
			if attr_path:
				raise ValueError( 'Legacy quantity/attributes paths are not supported by SIMBAD; '
					'use arguments="provider=vizier,catalog=<ID>" instead.' )
			
			self.route = '/'.join( route_parts )
			self.params = self.parse_argument( arguments )
			if self.format:
				self.params[ 'format' ] = self.format

			throw_if( 'time', time )
			self.timeout = time
			return self.request( route=self.route, params=self.params, time=self.timeout )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroCatalog'
			exception.method = "fetch_object( self, name: str, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any"
			Logger( ).write( exception )
			raise exception
	
	def cone_search( self, ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='',
			arguments: str='', data_format: str='json', time: int=20 ) -> Any:
		"""Query an astronomical coordinate cone.

		Purpose:
		    Validate coordinates, radius and format, reject unsupported legacy paths, and delegate
		    to request using the catalog route.

		Args:
		    ra (str): Nonblank right ascension interpreted in degrees.
		    dec (str): Nonblank declination interpreted in degrees.
		    radius (int): Positive cone radius in arcminutes. Defaults to 2.
		    quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
		        string.
		    attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
		        rejected. Defaults to an empty string.
		    arguments (str): Comma- or newline-separated provider options, such as provider,
		        catalog, and row_limit. Defaults to an empty string.
		    data_format (str): json, csv, or tsv. Defaults to 'json'.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
		        and formatted_tables for CSV or TSV output.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'ra', ra )
			throw_if( 'dec', dec )
			self.right_ascension = ra
			self.declination = dec
			self.radius = radius
			throw_if( 'data_format', data_format )
			self.format = data_format
			if self.radius < 1:
				raise ValueError( 'radius must be positive.' )
			if self.format not in ('json', 'csv', 'tsv'):
				raise ValueError( 'Unsupported AstroCatalog output format.' )
			self.route = 'catalog'
			attr_path = self.normalize_attribute_path( quantity, attributes )
			if attr_path:
				raise ValueError( 'Legacy quantity/attributes paths are not supported by SIMBAD; '
					'use arguments="provider=vizier,catalog=<ID>" instead.' )
			
			self.params = self.parse_argument( arguments )
			self.params[ 'ra' ] = self.right_ascension
			self.params[ 'dec' ] = self.declination
			self.params[ 'radius' ] = str( self.radius )
			if self.format:
				self.params[ 'format' ] = self.format

			throw_if( 'time', time )
			self.timeout = time
			return self.request( route=self.route, params=self.params, time=self.timeout )
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroCatalog'
			exception.method = "cone_search( self, ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any"
			Logger( ).write( exception )
			raise exception
	
	def fetch( self, mode: str='object_query', query: str='', quantity: str='', attributes:str='',
			arguments: str='', ra: str='', dec: str='', radius: int=2,
			data_format: str='json', time: int=20 ) -> Any:
		"""Dispatch a catalog query.

		Purpose:
		    Select object_query or cone_search and delegate with the corresponding name or
		    coordinate arguments.

		Args:
		    mode (str): object_query or cone_search. Defaults to 'object_query'.
		    query (str): Object name for object_query. Defaults to an empty string; required in
		        object mode.
		    quantity (str): Legacy quantity path; nonblank content is rejected. Defaults to an empty
		        string.
		    attributes (str): Legacy comma-separated attribute path; nonblank parsed content is
		        rejected. Defaults to an empty string.
		    arguments (str): Comma- or newline-separated provider options, such as provider,
		        catalog, and row_limit. Defaults to an empty string.
		    ra (str): Nonblank right ascension interpreted in degrees. Defaults to an empty string;
		        required in cone mode.
		    dec (str): Nonblank declination interpreted in degrees. Defaults to an empty string;
		        required in cone mode.
		    radius (int): Positive cone radius in arcminutes. Defaults to 2.
		    data_format (str): json, csv, or tsv. Defaults to 'json'.
		    time (int): Request timeout in seconds. Defaults to 20.

		Returns:
		    Dict[str, Any]: Provider, catalog, retrieval mode, serialized tables, total row count,
		        and formatted_tables for CSV or TSV output.

		Raises:
		    Error: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'mode', mode )
			self.mode = mode
			self.quantity = quantity
			self.attributes = attributes
			self.arguments = arguments
			self.format = data_format

			throw_if( 'time', time )
			self.timeout = time
			if self.mode == 'object_query':
				throw_if( 'query', query )
				self.name = query
				return self.fetch_object( name=self.name, quantity=self.quantity,
					attributes=self.attributes, arguments=self.arguments,
					data_format=self.format, time=self.timeout )
			if self.mode == 'cone_search':
				throw_if( 'ra', ra )
				throw_if( 'dec', dec )
				self.right_ascension = ra
				self.declination = dec
				self.radius = radius
				return self.cone_search( ra=self.right_ascension,
					dec=self.declination, radius=self.radius, quantity=self.quantity,
					attributes=self.attributes, arguments=self.arguments,
					data_format=self.format, time=self.timeout )
			raise ValueError( "Unsupported mode. Use 'object_query' or 'cone_search'." )
		
		except Exception as exc:
			exception = Error( exc )
			exception.module = 'fetchers'
			exception.cause = 'AstroCatalog'
			exception.method = "fetch( self, mode: str='object_query', query: str='', quantity: str='', attributes:str='', arguments: str='', ra: str='', dec: str='', radius: int=2, data_format: str='json', time: int=20 ) -> Any"
			Logger( ).write( exception )
			raise exception
