# arxiv — Tool reference

Configure and invoke LangChain ArxivRetriever for scholarly search, using constructor defaults unless per-request overrides are supplied.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. 

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( question: str, max_documents: int | None=None, full_documents: bool | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
```

Retrieve scholarly documents from arXiv.

Purpose:
   Resolve optional overrides against constructor defaults, construct ArxivRetriever,
   invoke it with the query, and store the resulting documents.

Args:
   question (str): Nonblank scholarly search query.
   max_documents (int | None): Document limit; defaults to None to use the constructor setting.
   full_documents (bool | None): Full-document flag; defaults to None to use the constructor setting.
   include_metadata (bool | None): All-metadata flag; defaults to None to use the constructor setting.

Returns:
   List[Document]: Documents returned by the LangChain retriever.

Raises:
   Exception: Raised when validation, retriever construction, or retrieval fails.
