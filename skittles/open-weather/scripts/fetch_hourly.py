"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                fetch_hourly.py
      Author:                  Terry D. Eppler
      Created:                 05-31-2022

      Last Modified By:        Terry D. Eppler
      Last Modified On:        05-01-2025
  ******************************************************************************************
  <copyright file='fetch_hourly.py' company='Terry D. Eppler'>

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
    fetch_hourly.py — OpenWeather skill tool.
</summary>
  ******************************************************************************************
  
"""
from __future__ import annotations
from types import SimpleNamespace
import math
from typing import Any, Dict, Optional, Pattern, List, Tuple
import requests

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

def fetch_hourly( lat: float, long: float, zone: str='auto', forecast_days: int=7, past_days: int=0 ) -> Dict[ str, Any ] | None:
	"""Retrieve hourly weather by coordinates.

	Purpose:
	    Validate coordinates and timezone, submit configured hourly variables and requested
	    forecast and preceding days using a fixed thirty-second timeout.

	Args:
	    lat (float): Finite latitude in decimal degrees, from -90 through 90.
	    long (float): Finite longitude in decimal degrees, from -180 through 180.
	    zone (str): Nonblank provider timezone setting. Defaults to 'auto'.
	    forecast_days (int): Requested number of forecast days. Defaults to 7.
	    past_days (int): Requested number of preceding days. Defaults to 0.

	Returns:
	    Dict[str, Any]: Mode, location, latitude, longitude, timezone, endpoint URL, submitted
	        parameters, and decoded weather data.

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
	state.headers = { }
	state.agents = 'Mozilla/5.0 (compatible; Skittles/1.0)'
	state.location = None
	state.latitude = None
	state.longitude = None
	state.timezone = 'auto'
	state.mode = 'current'
	state.result_limit = 10
	state.past_days = 0
	state.forecast_days = 7
	state.geocode_url = 'https://geocoding-api.open-meteo.com/v1/search'
	state.forecast_url = 'https://api.open-meteo.com/v1/forecast'
	state.temperature_unit = 'fahrenheit'
	state.windspeed_unit = 'kn'
	state.precipitation_unit = 'inch'
	state.geocode_params = None
	state.params = None
	if 'User-Agent' not in state.headers:
		state.headers[ 'User-Agent' ] = state.agents

	state.current_metrics = [ 'temperature_2m', 'relative_humidity_2m', 'apparent_temperature',
			'is_day', 'precipitation', 'rain', 'showers', 'snowfall', 'weather_code',
			'cloud_cover', 'pressure_msl', 'surface_pressure', 'wind_speed_10m',
			'wind_direction_10m', 'wind_gusts_10m' ]

	state.hourly_metrics = [ 'temperature_2m', 'relative_humidity_2m', 'apparent_temperature',
			'precipitation_probability', 'precipitation', 'rain', 'showers', 'snowfall',
			'weather_code', 'cloud_cover', 'pressure_msl', 'surface_pressure', 'visibility',
			'wind_speed_10m', 'wind_direction_10m', 'wind_gusts_10m' ]

	state.daily_metrics = [ 'weather_code', 'temperature_2m_max', 'temperature_2m_min',
			'apparent_temperature_max', 'apparent_temperature_min', 'sunrise', 'sunset',
			'daylight_duration', 'sunshine_duration', 'precipitation_sum', 'rain_sum',
			'showers_sum', 'snowfall_sum', 'precipitation_hours',
			'precipitation_probability_max', 'wind_speed_10m_max', 'wind_gusts_10m_max',
			'wind_direction_10m_dominant' ]
	try:
		throw_if( 'lat', lat )
		throw_if( 'long', long )
		state.mode = 'hourly'
		state.latitude = lat
		state.longitude = long
		if not -90.0 <= state.latitude <= 90.0 or not -180.0 <= state.longitude <= 180.0 or not math.isfinite( state.latitude ) or not math.isfinite( state.longitude ):
			raise ValueError( 'Invalid latitude or longitude.' )
		throw_if( 'zone', zone )
		state.timezone = zone
		throw_if( 'past_days', past_days )
		state.past_days = past_days
		throw_if( 'forecast_days', forecast_days )
		state.forecast_days = forecast_days
		state.params = { 'latitude': state.latitude, 'longitude': state.longitude,
				'hourly': state.hourly_metrics, 'timezone': state.timezone,
				'forecast_days': state.forecast_days, 'past_days': state.past_days,
				'temperature_unit': state.temperature_unit,
				'wind_speed_unit': state.windspeed_unit,
				'precipitation_unit': state.precipitation_unit }

		state.url = state.forecast_url
		state.response = requests.get( state.url, params=state.params, headers=state.headers,
			timeout=30 )
		state.response.raise_for_status( )
		payload = state.response.json( )
		if not isinstance( payload, dict ):
			raise ValueError( 'Open-Meteo response must be a JSON object.' )
		if payload.get( 'error' ):
			raise ValueError( str( payload.get( 'reason', 'Open-Meteo request failed.' ) ) )

		return { 'mode': state.mode, 'location': state.location,
				'latitude': payload.get( 'latitude', state.latitude ),
				'longitude': payload.get( 'longitude', state.longitude ),
				'timezone': payload.get( 'timezone', state.timezone ), 'url': state.url,
				'params': state.params, 'data': payload }

	except Exception as e:
		raise
