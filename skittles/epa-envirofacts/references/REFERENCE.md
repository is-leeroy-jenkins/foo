# Epa Envirofacts — Reference

Retrieve supported EPA table records through path-based Envirofacts queries, apply optional state and facility filters, and package display-oriented records.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import EnviroFacts

provider = EnviroFacts( )
result = provider.fetch_table( table_name='TRI_FACILITY', limit=5 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
EnviroFacts( )
```

## Supported operations

### `fetch_table`

```python
fetch_table( self, table_name: str, state_code: str='', facility_name: str='', limit: int=25, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve a supported Envirofacts table.

Purpose:
   Build the encoded table path, retain descriptive filter parameters, retrieve records,
   and shape and summarize the result.

Args:
   table_name (str): TRI_FACILITY, TRI_RELEASE, or EF_W_EMISSIONS_SOURCE_GHG; trimmed and
       uppercased.
   state_code (str): Optional two-letter alphabetic code, trimmed and uppercased. Defaults
       to an empty string.
   facility_name (str): Optional facility-name filter. Defaults to an empty string.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   time (int): Positive integer HTTP timeout in seconds; booleans are rejected. Defaults to
       20.

Returns:
   Dict[str, Any]: Mode, table name, URL, descriptive parameters, summary, shaped rows, and
       raw record list.

Raises:
   Error: Raised when validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
