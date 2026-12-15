# Arxiv — Reference

Configure and invoke LangChain ArxivRetriever for scholarly search, using constructor defaults unless per-request overrides are supplied.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import ArXiv

provider = ArXiv( )
result = provider.fetch( question='machine learning', max_documents=3 )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. For LangChain documents inspect `page_content` and `metadata`. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
ArXiv(max_documents: int=5, full_documents: bool=False, include_metadata: bool=False  )
```

## Supported operations

### `fetch`

```python
fetch( self, question: str, max_documents: int | None=None, full_documents: bool | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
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
   Error: Raised when validation, retriever construction, or retrieval fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
