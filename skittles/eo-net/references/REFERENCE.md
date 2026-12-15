# Eo Net — Reference

Retrieve NASA EONET v3 event and category records using optional source, category, status, date and bounding-box filters, then shape and summarize records.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import EoNet

provider = EoNet( )
result = provider.fetch_categories( )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
EoNet( )
```

## Supported operations

### `fetch_events`

```python
fetch_events( self, source: str='', category: str='', status: str='open', limit: int=25, days: int=30, start_date: str='', end_date: str='', bbox: str='', time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve EONET natural events.

Purpose:
   Validate status, integer limit and lookback, optional date pair and bounding box, submit
   event filters including days even when explicit dates are supplied, and package shaped
   events.

Args:
   source (str): Optional event source filter. Defaults to an empty string.
   category (str): Optional event category filter. Defaults to an empty string.
   status (str): open, closed, or all; trimmed and converted to lowercase. Defaults to
       'open'.
   limit (int): Integer record limit from 1 through 500; booleans are rejected. Defaults to
       25.
   days (int): Integer lookback period from 1 through 3650; booleans are rejected. Defaults
       to 30.
   start_date (str): Optional start date parsed with YYYY-MM-DD; supply with end_date.
       Defaults to an empty string.
   end_date (str): Optional end date parsed with YYYY-MM-DD, on or after start_date.
       Defaults to an empty string.
   bbox (str): Optional comma-separated min_lon,max_lat,max_lon,min_lat bounds; finite
       longitude within -180 through 180 and latitude within -90 through 90, with strictly
       increasing west-to-east and south-to-north bounds. Defaults to an empty string.
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

### `fetch_categories`

```python
fetch_categories( self, time: int=20 ) -> Dict[ str, Any ] | None:
```

Retrieve EONET event categories.

Purpose:
   Request the categories endpoint without filters and package shaped category metadata.

Args:
   time (int): Positive integer HTTP request timeout in seconds; booleans are rejected.
       Defaults to 20.

Returns:
   Dict[str, Any]: Mode, endpoint URL, submitted parameters, summary, shaped rows, and raw
       provider data.

Raises:
   Error: Raised when argument validation, retrieval, or response processing fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
