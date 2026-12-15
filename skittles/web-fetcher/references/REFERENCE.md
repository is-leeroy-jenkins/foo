# Web Fetcher — Reference

Fetches web pages over HTTP and exposes text conversion, URL resolution, link discovery, structured extraction, and function-schema construction.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import WebFetcher

provider = WebFetcher( )
result = provider.fetch( url='https://example.com' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. For HTTP Result objects use the documented fields or `to_dict( )` after inspecting headers and content. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
WebFetcher( )
```

## Supported operations

### `fetch`

```python
fetch( self, url: str, time: int=10 ) -> Result | None:
```

Retrieve a web page over HTTP.

Purpose:
   Send a GET request with configured headers and timeout, check its status, store HTML and a BeautifulSoup tree, and wrap the response in Result.

Args:
   url (str): Nonblank target URL.
   time (int): Request timeout in seconds. Defaults to 10.

Returns:
   Result: Wrapper around the successful HTTP response.

Raises:
   Error: Raised when input validation, HTTP retrieval, parsing, or result construction fails.

### `html_to_text`

```python
html_to_text( self, html: str ) -> str:
```

Convert HTML into plain text.

Purpose:
   Remove script and style blocks, strip markup, and collapse whitespace, storing the resulting text.

Args:
   html (str): Nonblank HTML content.

Returns:
   str: Extracted text with whitespace collapsed.

Raises:
   Error: Raised when validation or text conversion fails.

### `extract_title`

```python
extract_title( self, html: str ) -> str:
```

Extract the HTML page title.

Purpose:
   Read the title through BeautifulSoup, falling back to a regular-expression search, and collapse whitespace.

Args:
   html (str): Nonblank HTML content.

Returns:
   str: Normalized title, or an empty string when absent.

Raises:
   Error: Raised when validation or title extraction fails.

### `extract_links`

```python
extract_links( self, base_url: str, html: str ) -> List[ str ]:
```

Extract unique page hyperlinks.

Purpose:
   Parse anchor elements, resolve their references, and retain valid distinct URLs in discovery order.

Args:
   base_url (str): Base URL for resolving links.
   html (str): Nonblank HTML content.

Returns:
   List[str]: Unique absolute HTTP or HTTPS hyperlinks.

Raises:
   Error: Raised when validation or extraction fails.

### `extract_structured_data`

```python
extract_structured_data( self, url: str, html: str, selected_methods: Optional[ List[ str ] ]=None ) -> Dict[ str, List[ str ] ]:
```

Extract selected HTML element groups.

Purpose:
   Run registered extractors for requested method names, ignore unknown names, and deduplicate each group while retaining discovery order.

Args:
   url (str): Page URL used to resolve links and images.
   html (str): Nonblank HTML content.
   selected_methods (Optional[List[str]]): Extractor method names. Defaults to None, which selects no groups.

Returns:
   Dict[str, List[str]]: Display labels mapped to distinct text or URL values.

Raises:
   Error: Raised when validation, parsing, or extraction fails.

### `scrape_paragraphs`

```python
scrape_paragraphs( self, uri: str ) -> List[ str ] | None:
```

Extract paragraphs from a web page.

Purpose:
   Fetch the page and return distinct paragraph text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted paragraph text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_lists`

```python
scrape_lists( self, uri: str ) -> List[ str ] | None:
```

Extract lists from a web page.

Purpose:
   Fetch the page and return distinct individual list-item text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted individual list-item text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_tables`

```python
scrape_tables( self, uri: str ) -> List[ str ] | None:
```

Extract tables from a web page.

Purpose:
   Fetch the page and return distinct individual table header and data cell text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted individual table header and data cell text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_articles`

```python
scrape_articles( self, uri: str ) -> List[ str ] | None:
```

Extract articles from a web page.

Purpose:
   Fetch the page and return distinct article element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted article element text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_headings`

```python
scrape_headings( self, uri: str ) -> List[ str ] | None:
```

Extract headings from a web page.

Purpose:
   Fetch the page and return distinct heading text from h1 through h6 elements in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted heading text from h1 through h6 elements, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_divisions`

```python
scrape_divisions( self, uri: str ) -> List[ str ] | None:
```

Extract divisions from a web page.

Purpose:
   Fetch the page and return distinct div element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted div element text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_sections`

```python
scrape_sections( self, uri: str ) -> List[ str ] | None:
```

Extract sections from a web page.

Purpose:
   Fetch the page and return distinct section element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted section element text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_blockquotes`

```python
scrape_blockquotes( self, uri: str ) -> List[ str ] | None:
```

Extract blockquotes from a web page.

Purpose:
   Fetch the page and return distinct blockquote text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted blockquote text, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_hyperlinks`

```python
scrape_hyperlinks( self, uri: str ) -> List[ str ] | None:
```

Extract hyperlinks from a web page.

Purpose:
   Fetch the page and return distinct absolute HTTP or HTTPS anchor URLs in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted absolute HTTP or HTTPS anchor URLs, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

### `scrape_images`

```python
scrape_images( self, uri: str ) -> List[ str ] | None:
```

Extract images from a web page.

Purpose:
   Fetch the page and return distinct absolute HTTP or HTTPS image source URLs in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted absolute HTTP or HTTPS image source URLs, or an empty list when none are found.

Raises:
   Error: Raised when validation, retrieval, or extraction fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
