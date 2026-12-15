# Google Drive — Reference

Construct and invoke LangChain GoogleDriveRetriever using configured credential paths, query templates, folder and MIME filters, and document or snippet mode.

## Installation and configuration

Run from the skill directory using a dedicated Python environment. Install the dependencies listed in [requirements.txt](../requirements.txt) through `python -m pip install -r requirements.txt`.

Environment settings read by the local configuration: `GOOGLE_DRIVE_FOLDER_ID`, `GOOGLE_ACCOUNT_CREDENTIALS`, `GOOGLE_DRIVE_TOKEN_PATH`. Set credentials before importing the module; some settings are optional or provider-specific. Do not print credentials.

## Direct invocation

```python
from scripts.fetchers import GoogleDrive

provider = GoogleDrive( )
result = provider.fetch( question='annual report' )
```

The example illustrates the interface, not a verified live response. Replace any placeholder identifiers with actual provider values. The class returns native Python objects; no JSON conversion is imposed. For LangChain documents inspect `page_content` and `metadata`. Do not share raw credentials or authenticated request metadata.

## Constructor

```python
GoogleDrive( )
```

## Supported operations

### `mime_options`

```python
mime_options( self ) -> List[ str ]:
```

Return MIME filter options.

Purpose:
   Expose MIME types supported by the wrapper, including a blank option for no filter.

Returns:
   List[str]: Supported MIME filter strings.

### `template_options`

```python
template_options( self ) -> List[ str ]:
```

Return Drive query templates.

Purpose:
   Expose the supported folder, text, name, and MIME query templates.

Returns:
   List[str]: Supported template identifiers.

### `mode_options`

```python
mode_options( self ) -> List[ str ]:
```

Return retrieval mode options.

Purpose:
   Expose the document and snippet modes accepted by fetch.

Returns:
   List[str]: documents and snippets.

### `fetch`

```python
fetch( self, question: str, folder_id: str='root', results: int=10, template: str='gdrive-query', mime_type: str=None, mode: str='documents' ) -> List[ Document ] | None:
```

Retrieve matching Google Drive documents.

Purpose:
   Validate the selected template, mode, result range, and optional MIME filter.
   Use a wildcard for an empty query in supported folder or MIME templates, construct the
   retriever with configured credential paths, and invoke it.

Args:
   question (str): Search text; may be empty for all-in-folder or MIME-only templates.
   folder_id (str): Nonblank target folder identifier. Defaults to root.
   results (int): Requested result count from 1 through 100. Defaults to 10.
   template (str): Supported query template identifier. Defaults to gdrive-query.
   mime_type (str | None): Optional supported MIME filter. Defaults to None.
   mode (str): documents or snippets. Defaults to documents.

Returns:
   List[Document]: Documents returned by the LangChain retriever.

Raises:
   Error: Raised when validation, retriever construction, or retrieval fails.

## Failure handling

Provider methods may raise the local `scripts.boogr.Error` or return None as documented. Inspect results before use; do not treat an empty response as successful retrieval. Internal helper methods and provider state are not part of the recommended agent interface.
