# google-search — Tool reference

Submit web or image search requests to the configured programmable search engine and retain the decoded provider payload without transforming search records.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOOGLE_API_KEY`, `GOOGLE_CSE_ID`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( keywords: str, results: int=10, start: int=1, exact_terms: str='', exclude_terms: str='', file_type: str='', date_restrict: str='', gl: str='', lr: str='', safe: str='off', search_type: str='', site_search: str='', site_search_filter: str='', sort: str='', img_size: str='', img_type: str='', img_color_type: str='', img_dominant_color: str='', time: int=10, cse_id: str=None ) ->  Dict[ str, Any ] | None:
```

Execute a Google Custom Search request.

Purpose:
   Validate the nonblank query and requested result bounds, retain any supplied search engine
   override, assemble search filters, send an HTTP GET request, and store the decoded JSON
   response. Image filters are included only for image searches.

Args:
   keywords (str): Nonblank search query.
   results (int): Requested number of results, from 1 through 10. Defaults to 10.
   start (int): One-based start index, from 1 through 91. Defaults to 1.
   exact_terms (str): Required exact phrase. Defaults to an empty string.
   exclude_terms (str): Excluded search terms. Defaults to an empty string.
   file_type (str): File extension restriction. Defaults to an empty string.
   date_restrict (str): Relative date restriction expression. Defaults to an empty string.
   gl (str): Country code for geographic relevance. Defaults to an empty string.
   lr (str): Language restriction expression. Defaults to an empty string.
   safe (str): SafeSearch setting. Defaults to 'off'.
   search_type (str): Search type; 'image' enables image filters. Defaults to an empty string
       for web search.
   site_search (str): Site to include or exclude. Defaults to an empty string.
   site_search_filter (str): Site inclusion or exclusion setting. Defaults to an empty
       string.
   sort (str): Provider sort expression. Defaults to an empty string.
   img_size (str): Image size filter. Defaults to an empty string.
   img_type (str): Image type filter. Defaults to an empty string.
   img_color_type (str): Image color type filter. Defaults to an empty string.
   img_dominant_color (str): Dominant image color filter. Defaults to an empty string.
   time (int): HTTP request timeout in seconds. Defaults to 10.
   cse_id (str | None): Optional search engine override retained by the instance; defaults to
       None to keep the current identifier.

Returns:
   Dict[str, Any]: Decoded Custom Search JSON response, without record normalization.

Raises:
   Exception: Raised when validation, HTTP retrieval, or JSON decoding fails.
