# Open Aq — Reference

Retrieve country, provider, parameter, location, and latest-measurement resources through OpenAQ v3, validate geographic and pagination arguments, and package shaped records.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `OPENAQ_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import OpenAQ

provider = OpenAQ( )
result = provider.fetch_countries( limit=5 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
OpenAQ( )
```

## Supported operations

### `fetch_countries`

```python
fetch_countries( self, providers_id: str='', parameters_id: str='', limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_providers`

```python
fetch_providers( self, limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_parameters`

```python
fetch_parameters( self, limit: int=100, page: int=1, time: int=20 ) -> (Dict[ str, Any ] | None):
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_parameter_latest`

```python
fetch_parameter_latest( self, parameter_id: int, limit: int=100, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_locations`

```python
fetch_locations( self, country_id: int=None, coordinates: str='', radius: int=25000, providers_id: str='', parameters_id: str='', limit: int=25, page: int=1, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

### `fetch_latest`

```python
fetch_latest( self, location_id: int, time: int=20 ) -> Dict[ str, Any ] | None:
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
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
