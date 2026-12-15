# web-fetcher — Tool reference

Fetches web pages over HTTP and exposes text conversion, URL resolution, link discovery, structured extraction, and function-schema construction.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( url: str, time: int=10 ) -> Result | None:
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
   Exception: Raised when input validation, HTTP retrieval, parsing, or result construction fails.

### `html_to_text.py`

```python
from scripts.html_to_text import html_to_text
```

```python
html_to_text( html: str ) -> str:
```

Convert HTML into plain text.

Purpose:
   Remove script and style blocks, strip markup, and collapse whitespace, storing the resulting text.

Args:
   html (str): Nonblank HTML content.

Returns:
   str: Extracted text with whitespace collapsed.

Raises:
   Exception: Raised when validation or text conversion fails.

### `coerce_items.py`

```python
from scripts.coerce_items import coerce_items
```

```python
coerce_items( value: Any ) -> List[ str ]:
```

Convert extraction values into strings.

Purpose:
   Convert a scalar into a single string, convert non-None list entries to strings, or return an empty list for None.

Args:
   value (Any): Scalar, list, or None to convert.

Returns:
   List[str]: Converted strings in input order.

### `extract_title.py`

```python
from scripts.extract_title import extract_title
```

```python
extract_title( html: str ) -> str:
```

Extract the HTML page title.

Purpose:
   Read the title through BeautifulSoup, falling back to a regular-expression search, and collapse whitespace.

Args:
   html (str): Nonblank HTML content.

Returns:
   str: Normalized title, or an empty string when absent.

Raises:
   Exception: Raised when validation or title extraction fails.

### `truncate_text.py`

```python
from scripts.truncate_text import truncate_text
```

```python
truncate_text( text: str, limit: int=12000 ) -> str:
```

Limit text to a character count.

Purpose:
   Return the original text when it fits; otherwise slice to the requested count and append a truncation marker.

Args:
   text (str): Nonblank text to shorten.
   limit (int): Requested character count before the marker. Defaults to 12000.

Returns:
   str: Original or truncated text with a marker when shortened.

Raises:
   Exception: Raised when validation or truncation fails.

### `normalize_url.py`

```python
from scripts.normalize_url import normalize_url
```

```python
normalize_url( base_url: str, href: str ) -> str:
```

Resolve a hyperlink to an HTTP URL.

Purpose:
   Resolve relative references against the base URL, remove fragments, and supply a root path when absent. Reject unsupported schemes and hostless URLs.

Args:
   base_url (str): Base URL for resolving the reference.
   href (str): Hyperlink reference to resolve.

Returns:
   str: Absolute HTTP or HTTPS URL, or an empty string for rejected references or errors.

### `same_domain.py`

```python
from scripts.same_domain import same_domain
```

```python
same_domain( left_url: str, right_url: str ) -> bool:
```

Compare the network locations of two URLs.

Purpose:
   Compare parsed network locations case-insensitively; ports remain part of the comparison.

Args:
   left_url (str): First URL.
   right_url (str): Second URL.

Returns:
   bool: True when both have the same nonempty network location; otherwise False, including errors.

### `extract_links.py`

```python
from scripts.extract_links import extract_links
```

```python
extract_links( base_url: str, html: str ) -> List[ str ]:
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
   Exception: Raised when validation or extraction fails.

### `extract_structured_data.py`

```python
from scripts.extract_structured_data import extract_structured_data
```

```python
extract_structured_data( url: str, html: str, selected_methods: Optional[ List[ str ] ]=None ) -> Dict[ str, List[ str ] ]:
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
   Exception: Raised when validation, parsing, or extraction fails.

### `scrape_paragraphs.py`

```python
from scripts.scrape_paragraphs import scrape_paragraphs
```

```python
scrape_paragraphs( uri: str ) -> List[ str ] | None:
```

Extract paragraphs from a web page.

Purpose:
   Fetch the page and return distinct paragraph text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted paragraph text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_lists.py`

```python
from scripts.scrape_lists import scrape_lists
```

```python
scrape_lists( uri: str ) -> List[ str ] | None:
```

Extract lists from a web page.

Purpose:
   Fetch the page and return distinct individual list-item text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted individual list-item text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_tables.py`

```python
from scripts.scrape_tables import scrape_tables
```

```python
scrape_tables( uri: str ) -> List[ str ] | None:
```

Extract tables from a web page.

Purpose:
   Fetch the page and return distinct individual table header and data cell text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted individual table header and data cell text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_articles.py`

```python
from scripts.scrape_articles import scrape_articles
```

```python
scrape_articles( uri: str ) -> List[ str ] | None:
```

Extract articles from a web page.

Purpose:
   Fetch the page and return distinct article element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted article element text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_headings.py`

```python
from scripts.scrape_headings import scrape_headings
```

```python
scrape_headings( uri: str ) -> List[ str ] | None:
```

Extract headings from a web page.

Purpose:
   Fetch the page and return distinct heading text from h1 through h6 elements in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted heading text from h1 through h6 elements, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_divisions.py`

```python
from scripts.scrape_divisions import scrape_divisions
```

```python
scrape_divisions( uri: str ) -> List[ str ] | None:
```

Extract divisions from a web page.

Purpose:
   Fetch the page and return distinct div element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted div element text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_sections.py`

```python
from scripts.scrape_sections import scrape_sections
```

```python
scrape_sections( uri: str ) -> List[ str ] | None:
```

Extract sections from a web page.

Purpose:
   Fetch the page and return distinct section element text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted section element text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_blockquotes.py`

```python
from scripts.scrape_blockquotes import scrape_blockquotes
```

```python
scrape_blockquotes( uri: str ) -> List[ str ] | None:
```

Extract blockquotes from a web page.

Purpose:
   Fetch the page and return distinct blockquote text in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted blockquote text, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_hyperlinks.py`

```python
from scripts.scrape_hyperlinks import scrape_hyperlinks
```

```python
scrape_hyperlinks( uri: str ) -> List[ str ] | None:
```

Extract hyperlinks from a web page.

Purpose:
   Fetch the page and return distinct absolute HTTP or HTTPS anchor URLs in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted absolute HTTP or HTTPS anchor URLs, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.

### `scrape_images.py`

```python
from scripts.scrape_images import scrape_images
```

```python
scrape_images( uri: str ) -> List[ str ] | None:
```

Extract images from a web page.

Purpose:
   Fetch the page and return distinct absolute HTTP or HTTPS image source URLs in discovery order.

Args:
   uri (str): Nonblank target page URL.

Returns:
   List[str]: Extracted absolute HTTP or HTTPS image source URLs, or an empty list when none are found.

Raises:
   Exception: Raised when validation, retrieval, or extraction fails.
