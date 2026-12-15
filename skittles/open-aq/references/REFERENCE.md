# open-aq — Tool reference

Retrieve country, provider, parameter, location, and latest-measurement resources through OpenAQ v3, validate geographic and pagination arguments, and package shaped records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `OPENAQ_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `validate_coordinates.py`

```python
from scripts.validate_coordinates import validate_coordinates
```

```python
validate_coordinates( coordinates: str='' ) -> str:
```

Validate and serialize a coordinate pair.

Purpose:
   Allow blank or parse two finite numeric coordinates, validate geographic ranges, and
   serialize latitude then longitude.

Args:
   coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
       from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
       empty string.

Returns:
   str: Comma-separated floating-point coordinates or an empty string.

Raises:
   Exception: Raised when the supplied value fails validation.

### `validate_radius.py`

```python
from scripts.validate_radius import validate_radius
```

```python
validate_radius( radius: int ) -> int:
```

Validate the geographic search radius.

Purpose:
   Delegate positive integer validation with maximum 100000.

Args:
   radius (int): Integer search radius from 1 through 100000; booleans are rejected.

Returns:
   int: Original accepted radius.

Raises:
   Exception: Raised when the supplied value fails validation.

### `coalesce_results.py`

```python
from scripts.coalesce_results import coalesce_results
```

```python
coalesce_results( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Extract OpenAQ result objects.

Purpose:
   Filter a list payload or a dictionary's results list to dictionaries; return an empty
   list for other input.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Extracted result dictionaries.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_resource_rows.py`

```python
from scripts.shape_resource_rows import shape_resource_rows
```

```python
shape_resource_rows( payload: Any, resource_name: str ) -> List[ Dict[ str, Any ] ]:
```

Shape OpenAQ resource metadata.

Purpose:
   Extract identifier, name, display name, code, resource label and date bounds; include
   parameter count and first parameter for nonempty parameter lists.

Args:
   payload (Any): Decoded provider response.
   resource_name (str): Nonblank resource label.

Returns:
   List[Dict[str, Any]]: Display-oriented resource metadata rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_location_rows.py`

```python
from scripts.shape_location_rows import shape_location_rows
```

```python
shape_location_rows( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Shape monitoring location records.

Purpose:
   Extract location identifiers, names, locality, timezone, country, provider or owner,
   parameter metadata, coordinates and date bounds.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Display-oriented monitoring location rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `shape_latest_rows.py`

```python
from scripts.shape_latest_rows import shape_latest_rows
```

```python
shape_latest_rows( payload: Any ) -> List[ Dict[ str, Any ] ]:
```

Shape latest measurement records.

Purpose:
   Extract location and sensor identifiers, parameter metadata, measured value, unit, UTC
   datetime or supplied date value, period label, and coordinates.

Args:
   payload (Any): Decoded provider response.

Returns:
   List[Dict[str, Any]]: Display-oriented latest measurement rows.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `summarize_rows.py`

```python
from scripts.summarize_rows import summarize_rows
```

```python
summarize_rows( rows: List[ Dict[ str, Any ] ] ) -> Dict[ str, Any ]:
```

Summarize shaped OpenAQ records.

Purpose:
   Count rows and extract first-row resource, parameter and country labels using alternate
   display fields.

Args:
   rows (List[Dict[str, Any]]): Shaped row dictionaries.

Returns:
   Dict[str, Any]: Count, first_result, first_parameter, and first_country.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_countries.py`

```python
from scripts.fetch_countries import fetch_countries
```

```python
fetch_countries( providers_id: str='', parameters_id: str='', limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve OpenAQ country resources.

Purpose:
   Validate pagination, attach optional provider and parameter filters, request countries
   and shape resource metadata.

Args:
   providers_id (str): Optional provider identifier filter text. Defaults to an empty
       string.
   parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
       string.
   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
       100.
   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_providers.py`

```python
from scripts.fetch_providers import fetch_providers
```

```python
fetch_providers( limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve OpenAQ providers.

Purpose:
   Validate page size and page number, request the providers endpoint, and shape resource
   metadata.

Args:
   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
       100.
   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_parameters.py`

```python
from scripts.fetch_parameters import fetch_parameters
```

```python
fetch_parameters( limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
```

Retrieve OpenAQ parameters.

Purpose:
   Validate page size and page number, request the parameters endpoint, and shape resource
   metadata.

Args:
   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
       100.
   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_parameter_latest.py`

```python
from scripts.fetch_parameter_latest import fetch_parameter_latest
```

```python
fetch_parameter_latest( parameter_id: int, limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest measurements by parameter.

Purpose:
   Validate parameter identifier and pagination, request its latest endpoint, shape
   measurement records, and retain descriptive parameter metadata.

Args:
   parameter_id (int): Positive integer parameter identifier.
   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
       100.
   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_locations.py`

```python
from scripts.fetch_locations import fetch_locations
```

```python
fetch_locations( country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str='', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve OpenAQ monitoring locations.

Purpose:
   Validate optional country identifier, coordinate pair, radius and pagination, attach
   optional provider and parameter filters, and shape location results. Radius is submitted
   even when coordinates are omitted.

Args:
   country_id (int | None): Optional positive integer country identifier. Defaults to None.
   coordinates (str): Optional comma-separated latitude,longitude pair; finite latitude
       from -90 through 90 and longitude from -180 through 180 degrees. Defaults to an
       empty string.
   radius (int): Integer search radius from 1 through 100000; booleans are rejected.
       Defaults to 25000.
   providers_id (str): Optional provider identifier filter text. Defaults to an empty
       string.
   parameters_id (str): Optional parameter identifier filter text. Defaults to an empty
       string.
   limit (int): Integer page size from 1 through 1000; booleans are rejected. Defaults to
       25.
   page (int): Positive integer page number; booleans are rejected. Defaults to 1.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.

### `fetch_latest.py`

```python
from scripts.fetch_latest import fetch_latest
```

```python
fetch_latest( location_id: int, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve latest measurements by location.

Purpose:
   Validate the location identifier, request its latest endpoint without pagination
   arguments, and shape measurement records.

Args:
   location_id (int): Positive integer location identifier.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, request parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Exception: Raised when validation, retrieval, or response processing fails.
