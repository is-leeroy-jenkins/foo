# wikipedia — Tool reference

Construct and invoke LangChain WikipediaRetriever to obtain article documents with configurable language, document limit, and metadata options.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( question: str, language: str | None=None, max_documents: int | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
```

Retrieve Wikipedia article documents.

Purpose:
   Resolve per-request overrides against constructor defaults, construct
   WikipediaRetriever, invoke it with the search text, and store the resulting documents.

Args:
   question (str): Nonblank Wikipedia search query.
   language (str | None): Wikipedia language code; defaults to None to use the constructor setting.
   max_documents (int | None): Document limit; defaults to None to use the constructor setting.
   include_metadata (bool | None): All-metadata flag; defaults to None to use the constructor setting.

Returns:
   List[Document]: Documents returned by the LangChain retriever.

Raises:
   Exception: Raised when validation, retriever construction, or retrieval fails.
