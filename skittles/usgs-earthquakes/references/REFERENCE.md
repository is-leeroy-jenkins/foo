# Usgs Earthquakes — Reference

Retrieve predefined earthquake summary feeds or filtered FDSN event searches, shape GeoJSON features into rows, and package raw data and summary statistics.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import USGSEarthquakes

provider = USGSEarthquakes( )
result = provider.fetch_feed( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
USGSEarthquakes( )
```

## Supported operations

### `fetch_feed`

```python
fetch_feed( self, feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a predefined earthquake feed.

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

### `fetch_search`

```python
fetch_search( self, start_date: str, end_date: str, min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str='earthquake', latitude: float | None=None, longitude: float | None=None, max_radius_km: float | None=None, time: int=20 ) -> Dict[ str, Any ] | None:
```

Search USGS earthquake events.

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

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
