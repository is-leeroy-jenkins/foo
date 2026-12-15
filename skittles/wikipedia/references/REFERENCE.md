# Wikipedia — Reference

Construct and invoke LangChain WikipediaRetriever to obtain article documents with configurable language, document limit, and metadata options.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

## Direct invocation

```python
from scripts.fetchers import Wikipedia

provider = Wikipedia( )
result = provider.fetch( question='Machine learning' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. For LangChain documents inspect `page_content` and `metadata`. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
Wikipedia(language: str='en', max_documents: int=5, include_metadata: bool=False  )
```

## Supported operations

### `fetch`

```python
fetch( self, question: str, language: str | None=None, max_documents: int | None=None, include_metadata: bool | None=None ) -> List[ Document ] | None:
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
   Error: Raised when validation, retriever construction, or retrieval fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
