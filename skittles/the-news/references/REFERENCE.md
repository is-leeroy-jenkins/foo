# the-news — Tool reference

Construct endpoint-specific news queries using configured credentials and return decoded JSON for article searches, top news, grouped headlines, and source listings.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `THENEWSAPI_API_KEY`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( endpoint: str='all', query: str='', language: str='en', categories: str='', exclude_categories: str='', locale: str='', domains: str='', exclude_domains: str='', source_ids: str='', exclude_source_ids: str='', published_after: str='', published_before: str='', published_on: str='', sort: str='published_at', limit: int=10, page: int=1, include_similar: bool=True, headlines_per_category: int=6, time: int=10 ) -> Dict[ str, Any ]:
```

Retrieve news articles, headlines, or sources.

Purpose:
   Select the requested endpoint, assemble only its applicable filters with the configured
   API token, send an HTTP GET request, check its status, and return decoded JSON.

Args:
   endpoint (str): Supported endpoint: all, top, headlines, or sources. Defaults to 'all'.
   query (str): Article search expression for all and top. Defaults to an empty string.
   language (str): Language filter. Defaults to 'en'.
   categories (str): Included categories for all, top, and sources. Defaults to an empty
       string.
   exclude_categories (str): Excluded categories for all, top, and sources. Defaults to an
       empty string.
   locale (str): Locale filter for top and headlines. Defaults to an empty string.
   domains (str): Included publisher domains for article and headline retrieval. Defaults to
       an empty string.
   exclude_domains (str): Excluded publisher domains for article and headline retrieval.
       Defaults to an empty string.
   source_ids (str): Included source identifiers for article and headline retrieval. Defaults
       to an empty string.
   exclude_source_ids (str): Excluded source identifiers for article and headline retrieval.
       Defaults to an empty string.
   published_after (str): Lower publication-date filter for all and top. Defaults to an empty
       string.
   published_before (str): Upper publication-date filter for all and top. Defaults to an
       empty string.
   published_on (str): Exact publication-date filter for article and headline retrieval.
       Defaults to an empty string.
   sort (str): Article sort expression for all and top. Defaults to 'published_at'.
   limit (int): Requested article count for all and top. Defaults to 10.
   page (int): Requested result page for all, top, and sources. Defaults to 1.
   include_similar (bool): Include similar articles in headlines mode. Defaults to True.
   headlines_per_category (int): Requested headlines per category in headlines mode. Defaults
       to 6.
   time (int): HTTP request timeout in seconds. Defaults to 10.

Returns:
   Dict[str, Any]: Decoded provider JSON, whose structure depends on the endpoint.

Raises:
   Exception: Raised when validation, HTTP retrieval, or JSON decoding fails.
