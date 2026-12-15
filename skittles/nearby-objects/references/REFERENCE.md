# nearby-objects — Tool reference

Retrieve close approaches, small-body object details, human-accessible target summaries and individual objects, and fireball observations through JPL SSD endpoints.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_nhats_options.py`

```python
from scripts.validate_nhats_options import validate_nhats_options
```

```python
validate_nhats_options( dv: float, dur: int, stay: int, launch: str ) -> None:
```

Validate NHATS mission filters.

Purpose:
   Store the supplied mission filters and check allowed delta-v, duration, stay, and
   launch-window values.

Args:
   dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
   dur (int): Mission duration in days, 60 through 450 in 30-day increments.
   stay (int): Stay duration in days: 8, 16, 24, or 32.
   launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
       2020-2045.

Returns:
   None: Stores validated mission filter state; no value is returned.

Raises:
   Exception: Raised when required mission filters are missing or outside the accepted values.

### `fetch_close_approaches.py`

```python
from scripts.fetch_close_approaches import fetch_close_approaches
```

```python
fetch_close_approaches( start_date: str, end_date: str, dist_max: str='10LD', body: str='Earth', sort: str='date', limit: int=20, time: int=20 ) -> Dict[ str, Any ]:
```

Retrieve small-body close approaches.

Purpose:
   Validate dates, record limit, distance expression and sort field, then query cad.api and
   package its tabular response.

Args:
   start_date (str): Start date parsed as YYYY-MM-DD.
   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
   dist_max (str): Maximum distance with numeric magnitude and LD, au, AU, km, or KM
       suffix. Defaults to '10LD'.
   body (str): Close-approach body filter. Defaults to 'Earth'.
   sort (str): date, dist, dist-min, v-inf, v-rel, h, or object; a leading minus requests
       descending order. Defaults to 'date'.
   limit (int): Positive requested record count. Defaults to 20.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_object_lookup.py`

```python
from scripts.fetch_object_lookup import fetch_object_lookup
```

```python
fetch_object_lookup( query: str, query_type: str='sstr', include_physical: bool = True, include_close_approaches: bool=True, ca_body: str='Earth', include_discovery: bool = True, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve small-body object details.

Purpose:
   Validate the search selector, assemble optional physical, close-approach and discovery
   flags, and query sbdb.api.

Args:
   query (str): Nonblank object search value.
   query_type (str): Search selector: sstr, spk, or des. Defaults to 'sstr'.
   include_physical (bool): Include physical parameters. Defaults to True.
   include_close_approaches (bool): Include close-approach data. Defaults to True.
   ca_body (str): Body filter for included close approaches. Defaults to 'Earth'.
   include_discovery (bool): Include discovery data. Defaults to True.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_nhats_summary.py`

```python
from scripts.fetch_nhats_summary import fetch_nhats_summary
```

```python
fetch_nhats_summary( dv: float=6.0, dur: int=360, stay: int=8, launch: str = '2020-2045', h: float=26.0, occ: int=7, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve human-accessible target summaries.

Purpose:
   Validate mission and magnitude filters and orbit condition code, then request NHATS
   summary data.

Args:
   dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
       Defaults to 6.0.
   dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
       360.
   stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
   launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
       2020-2045. Defaults to '2020-2045'.
   h (float): Absolute magnitude threshold; accepted whole-number values 16 through 30.
       Defaults to 26.0.
   occ (int): Orbit condition code from 0 through 8. Defaults to 7.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_nhats_object.py`

```python
from scripts.fetch_nhats_object import fetch_nhats_object
```

```python
fetch_nhats_object( designation: str, dv: float=6.0, dur: int=360, stay: int = 8, launch: str='2020-2045', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve accessibility data for a designated object.

Purpose:
   Validate the object designation and mission filters and request individual NHATS data.

Args:
   designation (str): Nonblank small-body designation.
   dv (float): Delta-v threshold in km/s; accepted whole-number values 4 through 12.
       Defaults to 6.0.
   dur (int): Mission duration in days, 60 through 450 in 30-day increments. Defaults to
       360.
   stay (int): Stay duration in days: 8, 16, 24, or 32. Defaults to 8.
   launch (str): Launch window: 2020-2025, 2025-2030, 2030-2035, 2035-2040, 2040-2045, or
       2020-2045. Defaults to '2020-2045'.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, and decoded provider data.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch_fireballs.py`

```python
from scripts.fetch_fireballs import fetch_fireballs
```

```python
fetch_fireballs( date_min: str='', limit: int=20, time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve fireball observations.

Purpose:
   Validate the record limit and optional minimum date, then query fireball.api and package
   its tabular response.

Args:
   date_min (str): Optional earliest date parsed as YYYY-MM-DD. Defaults to an empty
       string.
   limit (int): Positive requested record count. Defaults to 20.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters, count, fields, data rows, and provider signature.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.
