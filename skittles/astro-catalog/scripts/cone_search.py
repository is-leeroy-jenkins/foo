"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                cone_search.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='cone_search.py' company='Terry D. Eppler'>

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
    cone_search.py — AstroCatalog skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import csv
import io
import re
import time
import urllib.parse
from typing import Any, Dict, Optional, Pattern, List, Tuple
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astroquery.simbad import Simbad
from astroquery.vizier import Vizier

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

def cone_search( ra: str, dec: str, radius: int=2, quantity: str='', attributes: str='', arguments: str='', data_format: str='json', time: int=20 ) -> Any:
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
	    Exception: Raised when argument validation, provider retrieval, or response processing
	        fails.
	"""
	state = SimpleNamespace( )
	state.timeout = None
	state.headers = None
	state.response = None
	state.url = None
	state.result = None
	state.query = None
	state.base_url = 'https://simbad.cds.unistra.fr'
	state.provider = 'simbad'
	state.catalog = ''
	state.route = ''
	state.url = state.base_url
	state.response = None
	state.payload = None
	state.result = { }
	state.client = None
	state.coordinates = None
	state.search_radius = None
	state.format = 'json'
	state.name = None
	state.right_ascension = None
	state.declination = None
	state.radius = None
	state.params = { }
	state.headers = { }
	state.timeout = 20
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'

	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	if 'Accept' not in state.headers:
		state.headers[ 'Accept' ] = 'application/json'

	def normalize_attribute_path( quantity: str='', attributes: str='' ) -> str:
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

	def parse_argument( argument_string: str ) -> Dict[ str, Any ]:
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

	def request( route: str, params: Dict[ str, Any ] | None=None, time: int=20 ) -> Any:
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
		    Exception: Raised when argument validation, provider retrieval, or response processing
		        fails.
		"""
		try:
			throw_if( 'route', route )

			throw_if( 'time', time )
			state.timeout = time
			state.route = route.strip( ).lstrip( '/' )
			state.params = params if params is not None else { }
			state.format = str( state.params.get( 'format', 'json' ) ).strip( ).lower( )
			if state.format not in ('json', 'csv', 'tsv'):
				raise ValueError( 'Unsupported AstroCatalog output format.' )
			state.catalog = str( state.params.get( 'catalog', '' ) ).strip( )
			state.provider = str( state.params.get( 'provider',
				'vizier' if state.catalog else 'simbad' ) ).strip( ).lower( )
			if state.provider == 'transient':
				state.provider = 'vizier'
			if state.provider not in ('simbad', 'vizier'):
				raise ValueError( 'provider must be simbad, vizier, or transient.' )
			if state.provider == 'vizier' and not state.catalog:
				raise ValueError( 'A VizieR catalog identifier is required.' )
			state.base_url = ('https://simbad.cds.unistra.fr'
				if state.provider == 'simbad' else 'https://vizier.cds.unistra.fr')
			state.url = state.base_url
			state.response = None
			is_region = state.route == 'catalog'
			if is_region:
				throw_if( 'ra', state.params.get( 'ra' ) )
				throw_if( 'dec', state.params.get( 'dec' ) )
				state.right_ascension = str( state.params[ 'ra' ] )
				state.declination = str( state.params[ 'dec' ] )
				state.radius = int( state.params.get( 'radius', 2 ) )
				if state.radius < 1:
					raise ValueError( 'radius must be positive.' )
				state.coordinates = SkyCoord(
					state.right_ascension, state.declination,
					unit=(u.deg, u.deg), frame='icrs' )
				state.search_radius = state.radius * u.arcmin
			else:
				state.name = urllib.parse.unquote( state.route )
				throw_if( 'name', state.name )
			if state.provider == 'simbad':
				state.client = Simbad( )
				state.client.timeout = state.timeout
				state.payload = (state.client.query_region(
					state.coordinates, radius=state.search_radius )
					if is_region else state.client.query_object( state.name ))
				raw_tables = ([ ('SIMBAD', state.payload) ]
					if state.payload is not None else [ ])
			else:
				state.client = Vizier( row_limit=int( state.params.get( 'row_limit', 50 ) ) )
				state.client.TIMEOUT = state.timeout
				state.payload = (state.client.query_region(
					state.coordinates, radius=state.search_radius, catalog=state.catalog )
					if is_region else state.client.query_object(
					state.name, catalog=state.catalog ))
				raw_tables = [(str( key ), table)
					for key, table in state.payload.items( )]
			tables = [serialize_table( table, name )
				for name, table in raw_tables]
			state.result = { 'provider': state.provider, 'catalog': state.catalog,
				'mode': 'cone_search' if is_region else 'object_query',
				'tables': tables, 'count': sum( item[ 'count' ] for item in tables ) }
			if state.format in ('csv', 'tsv'):
				formatted: List[ Dict[ str, str ] ] = [ ]
				for name, table in raw_tables:
					output = io.StringIO( )
					table.write( output, format='ascii.csv' if state.format == 'csv'
						else 'ascii.tab', overwrite=True )
					formatted.append( { 'catalog': name, 'data': output.getvalue( ) } )
				state.result[ 'formatted_tables' ] = formatted
			return state.result
		except Exception as exc:
			raise

	def serialize_table( table: Table, catalog: str ) -> Dict[ str, Any ]:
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
		    Exception: Raised when validation or table serialization fails.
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
			raise

	try:
		throw_if( 'ra', ra )
		throw_if( 'dec', dec )
		state.right_ascension = ra
		state.declination = dec
		state.radius = radius
		throw_if( 'data_format', data_format )
		state.format = data_format
		if state.radius < 1:
			raise ValueError( 'radius must be positive.' )
		if state.format not in ('json', 'csv', 'tsv'):
			raise ValueError( 'Unsupported AstroCatalog output format.' )
		state.route = 'catalog'
		attr_path = normalize_attribute_path( quantity, attributes )
		if attr_path:
			raise ValueError( 'Legacy quantity/attributes paths are not supported by SIMBAD; '
				'use arguments="provider=vizier,catalog=<ID>" instead.' )

		state.params = parse_argument( arguments )
		state.params[ 'ra' ] = state.right_ascension
		state.params[ 'dec' ] = state.declination
		state.params[ 'radius' ] = str( state.radius )
		if state.format:
			state.params[ 'format' ] = state.format

		throw_if( 'time', time )
		state.timeout = time
		return request( route=state.route, params=state.params, time=state.timeout )
	except Exception as exc:
		raise
