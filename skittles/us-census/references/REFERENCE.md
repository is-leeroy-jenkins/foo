# Us Census — Reference

Retrieve dataset variable metadata and geographic data tables, applying variable selection and optional predicates and converting tabular JSON to column names and row dictionaries.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `CENSUS_API_KEY`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import CensusData

provider = CensusData( )
result = provider.fetch_variables( year='2022', dataset='acs/acs5' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
CensusData( )
```

## Supported operations

### `fetch_variables`

```python
fetch_variables( self, year: str, dataset: str, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve Census variable metadata.

Purpose:
   Validate vintage and dataset path, request variables.json without an API key, and reject
   non-object or error-bearing JSON.

Args:
   year (str): Four-digit Census dataset vintage.
   dataset (str): Dataset path containing slash-separated segments of letters, digits,
       underscores, or hyphens.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters excluding the key, and decoded variable metadata.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_data`

```python
fetch_data( self, year: str, dataset: str, fields: str, geography_for: str='', geography_in: str='', predicates: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve Census geographic data.

Purpose:
   Validate dataset identifiers, parse predicates and variables, require target geography,
   and attach optional parent geography and configured API key. Require a JSON table with a
   list header row and shape its records.

Args:
   year (str): Four-digit Census dataset vintage.
   dataset (str): Dataset path containing slash-separated segments of letters, digits,
       underscores, or hyphens.
   fields (str): Nonblank comma-separated Census variable names.
   geography_for (str): Required Census geography selector for the 'for' parameter.
   geography_in (str): Optional parent geography selector for the 'in' parameter. Defaults
       to an empty string.
   predicates (str): Optional newline-separated key=value filters. Defaults to an empty
       string.
   time (int): HTTP request timeout in seconds. Defaults to 20.

Returns:
   Dict[str, Any]: Mode, URL, parameters excluding the key, shaped columns and records, and
       raw tabular response.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
