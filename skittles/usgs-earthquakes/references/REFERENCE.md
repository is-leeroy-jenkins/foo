# usgs-earthquakes — Tool reference

Retrieve predefined earthquake summary feeds or filtered FDSN event searches, shape GeoJSON features into rows, and package raw data and summary statistics.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_feed.py`

```python
from scripts.validate_feed import validate_feed
```

```python
validate_feed( feed: str ) -> str:
```

Validate a predefined feed filename.

Purpose:
   Accept only the predefined combinations of magnitude/category prefix and hour, day,
   week, or month periods.

Args:
   feed (str): GeoJSON feed filename with prefix all, significant, 4.5, 2.5, or 1.0 and
       period hour, day, week, or month.

Returns:
   str: Original accepted feed filename.

Raises:
   Exception: Raised when the supplied value is missing, invalid, or outside the accepted
       constraints.

### `validate_magnitude.py`

```python
from scripts.validate_magnitude import validate_magnitude
```

```python
validate_magnitude( name: str, value: float ) -> float:
```

Validate an earthquake magnitude filter.

Purpose:
   Require a finite magnitude from zero through ten.

Args:
   name (str): Nonblank argument label used in validation messages.
   value (float): Finite magnitude from 0 through 10.

Returns:
   float: Original accepted magnitude.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `epoch_millis_to_iso.py`

```python
from scripts.epoch_millis_to_iso import epoch_millis_to_iso
```

```python
epoch_millis_to_iso( value: Any ) -> str:
```

Convert an epoch timestamp to UTC ISO text.

Purpose:
   Convert milliseconds since the Unix epoch to seconds and produce a timezone-aware UTC
   ISO string; return an empty string on missing or invalid input.

Args:
   value (Any): Epoch milliseconds convertible to float, or None.

Returns:
   str: UTC ISO 8601 datetime or an empty string.

### `shape_feature_rows.py`

```python
from scripts.shape_feature_rows import shape_feature_rows
```

```python
shape_feature_rows( features: List[ Dict[ str, Any ] ] ) -> List[ Dict[ str, Any ] ]:
```

Shape earthquake GeoJSON features.

Purpose:
   Extract event properties, longitude, latitude, depth, and UTC timestamps into
   display-oriented dictionaries.

Args:
   features (List[Dict[str, Any]]): GeoJSON feature dictionaries.

Returns:
   List[Dict[str, Any]]: Event rows containing identifiers, magnitude, location, times,
       alert, status, tsunami flag, felt reports, depth, coordinates, event type, and URL.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_features.py`

```python
from scripts.summarize_features import summarize_features
```

```python
summarize_features( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped earthquake rows.

Purpose:
   Count rows, find the greatest convertible magnitude and associated place, and retain the
   first nonempty event time encountered.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, maximum magnitude, strongest place, and most_recent (first
       nonempty event time, not necessarily chronological maximum).

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_feed.py`

```python
from scripts.fetch_feed import fetch_feed
```

```python
fetch_feed( feed: str='all_day.geojson', time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_search.py`

```python
from scripts.fetch_search import fetch_search
```

```python
fetch_search( start_date: str, end_date: str, min_magnitude: float=1.0, max_magnitude: float=10.0, limit: int=25, order_by: str='time', event_type: str='earthquake', latitude: float | None=None, longitude: float | None=None, max_radius_km: float | None=None, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Exception: Raised when validation, retrieval, or response processing fails.
