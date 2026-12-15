# space-weather — Tool reference

Map supported space-weather operations to DONKI endpoints, apply endpoint-specific filters, and package decoded event or notification data without exposing the API key in returned parameters.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `NASA_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch_endpoint.py`

```python
from scripts.fetch_endpoint import fetch_endpoint
```

```python
fetch_endpoint( endpoint: str, start_date: str, end_date: str, time: int=20, location: str='', catalog: str='', notification_type: str='', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
```

Retrieve a DONKI endpoint response.

Purpose:
   Validate the endpoint and paired date interval, add applicable IPS, CMEAnalysis, or
   notification filters, request JSON, check provider errors, and exclude the API key from
   returned parameters.

Args:
   endpoint (str): CME, CMEAnalysis, GST, IPS, FLR, SEP, MPC, RBE, HSS,
       WSAEnlilSimulations, or notifications.
   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date.
   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date.
   time (int): HTTP request timeout in seconds. Defaults to 20.
   location (str): Optional IPS location filter. Defaults to an empty string.
   catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to an empty string.
   notification_type (str): Optional notifications type filter. Defaults to an empty
       string.
   most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
       True.
   complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
   speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
   half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
       0.
   keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.

Returns:
   Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
       array or object.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( mode: str='cme', start_date: str='', end_date: str='', time: int=20, location: str='ALL', catalog: str='ALL', notification_type: str='all', most_accurate_only: bool=True, complete_entry_only: bool=True, speed: int=0, half_angle: int=0, keyword: str='' ) -> Dict[ str, Any ] | None:
```

Dispatch a DONKI retrieval operation.

Purpose:
   Map the selected operation to its provider endpoint and delegate with date and
   endpoint-specific filters.

Args:
   mode (str): cme, cme_analysis, gst, ips, flr, sep, mpc, rbe, hss, wsa_enlil, or
       notifications. Defaults to 'cme'.
   start_date (str): Start date parsed as YYYY-MM-DD; supply with end_date. Defaults to an
       empty string; omit both for provider defaults.
   end_date (str): End date parsed as YYYY-MM-DD, on or after start_date. Defaults to an
       empty string; omit both for provider defaults.
   time (int): HTTP request timeout in seconds. Defaults to 20.
   location (str): Optional IPS location filter. Defaults to 'ALL'.
   catalog (str): Optional IPS or CMEAnalysis catalog filter. Defaults to 'ALL'.
   notification_type (str): Optional notifications type filter. Defaults to 'all'.
   most_accurate_only (bool): Restrict CME analyses to most accurate entries. Defaults to
       True.
   complete_entry_only (bool): Restrict CME analyses to complete entries. Defaults to True.
   speed (int): Nonnegative CMEAnalysis speed filter. Defaults to 0.
   half_angle (int): CMEAnalysis half-angle filter from 0 through 180 degrees. Defaults to
       0.
   keyword (str): Optional CMEAnalysis keyword. Defaults to an empty string.

Returns:
   Dict[str, Any]: Mode, endpoint, URL, parameters excluding the API key, and decoded JSON
       array or object.

Raises:
   Exception: Raised when input validation, retrieval, or response processing fails.
