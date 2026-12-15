# web-crawler — Tool reference

Extends WebFetcher with optional Playwright rendering, per-page extraction, and breadth-first link traversal governed by page and depth limits.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( url: str, time: int=10 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> Result | None:
```

Retrieve a page using HTTP or Chromium.

Purpose:
   Use Playwright when enabled, storing rendered HTML and a parsed document; otherwise delegate to WebFetcher.fetch.

Args:
   url (str): Nonblank page URL.
   time (int): Timeout in seconds. Defaults to 10.

Returns:
   Result | None: HTTP response wrapper in HTTP mode; None in browser mode.

Raises:
   Exception: Raised when validation, retrieval, or rendering fails.

### `render_with_playwright.py`

```python
from scripts.render_with_playwright import render_with_playwright
```

```python
render_with_playwright( url: str, timeout: int=15 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> str:
```

Render a web page using Chromium.

Purpose:
   Launch Chromium, navigate to the requested URL, wait for network idle, obtain the rendered HTML, and close the browser on success.

Args:
   url (str): Nonblank page URL.
   timeout (int): Navigation and network-idle timeout in seconds for each operation. Defaults to 15.

Returns:
   str: Rendered page HTML.

Raises:
   Exception: Raised when validation or browser rendering fails.

### `scrape_page.py`

```python
from scripts.scrape_page import scrape_page
```

```python
scrape_page( url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, request_timeout: int=10, max_bytes: int=1000000 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> Dict[ str, Any ]:
```

Retrieve and extract a single page.

Purpose:
   Collect response metadata, links, selected text and HTML groups, and content size. Truncate HTML by UTF-8 byte count before extraction when the positive limit is exceeded; record failures in the result.

Args:
   url (str): Page URL.
   include_title (bool): Include page title. Defaults to True.
   include_basic_text (bool): Include extracted plain text. Defaults to True.
   include_raw_html (bool): Include raw or truncated HTML. Defaults to False.
   selected_methods (Optional[List[str]]): Registered extraction method names. Defaults to None, selecting no groups.
   request_timeout (int): Retrieval timeout in seconds. Defaults to 10.
   max_bytes (int): Maximum retained HTML bytes before extraction; nonpositive values disable truncation. Defaults to 1000000.

Returns:
   Dict[str, Any]: Page URL, status, encoding, title, plain text, HTML, links, structured data, errors, original byte count, and truncation flag.

### `crawl.py`

```python
from scripts.crawl import crawl
```

```python
crawl( seed_url: str, include_title: bool=True, include_basic_text: bool=True, include_raw_html: bool=False, selected_methods: Optional[ List[ str ] ]=None, recursive: bool=False, max_depth: int=1, max_pages: int=10, same_domain_only: bool=True, request_timeout: int=10, delay_seconds: float=0.25, max_bytes: int=1000000 , headers: Optional[ Dict[ str, str ] ]=None, use_playwright: bool=False ) -> Dict[ str, Any ]:
```

Traverse and extract linked pages.

Purpose:
   Process the normalized seed and optionally discovered links in breadth-first order, respecting depth, page, and host limits. Store collected pages and a traversal summary.

Args:
   seed_url (str): Nonblank absolute HTTP or HTTPS starting URL.
   include_title (bool): Include page titles. Defaults to True.
   include_basic_text (bool): Include plain text. Defaults to True.
   include_raw_html (bool): Include HTML. Defaults to False.
   selected_methods (Optional[List[str]]): Registered extraction method names. Defaults to None, selecting no groups.
   recursive (bool): Follow discovered links. Defaults to False.
   max_depth (int): Maximum link depth from the seed at depth zero. Defaults to 1.
   max_pages (int): Maximum number of processed pages. Defaults to 10.
   same_domain_only (bool): Restrict discovered links to the seed network location. Defaults to True.
   request_timeout (int): Per-page retrieval timeout in seconds. Defaults to 10.
   delay_seconds (float): Delay in seconds when queued pages remain; nonpositive values disable waiting. Defaults to 0.25.
   max_bytes (int): Per-page retained HTML byte limit; nonpositive values disable truncation. Defaults to 1000000.

Returns:
   Dict[str, Any]: Pages with traversal depths and summary metrics, configuration, timing, and visited and skipped URLs.

Raises:
   Exception: Raised when crawl setup or traversal fails; individual page failures are recorded in page results.
