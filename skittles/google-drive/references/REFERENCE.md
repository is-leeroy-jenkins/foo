# google-drive — Tool reference

Construct and invoke LangChain GoogleDriveRetriever using configured credential paths, query templates, folder and MIME filters, and document or snippet mode.

Install [requirements.txt](../requirements.txt) and execute from this skill directory. Applicable environment variables: `GOOGLE_DRIVE_FOLDER_ID`, `GOOGLE_ACCOUNT_CREDENTIALS`, `GOOGLE_DRIVE_TOKEN_PATH`.

Each file exposes an independently callable operation. The following signatures and descriptions are derived from the existing provider implementation. Inspect native results and handle exceptions; do not publish credential-bearing metadata.

### `mime_options.py`

```python
from scripts.mime_options import mime_options
```

```python
mime_options( ) -> List[ str ]:
```

Return MIME filter options.

Purpose:
   Expose MIME types supported by the wrapper, including a blank option for no filter.

Returns:
   List[str]: Supported MIME filter strings.

### `template_options.py`

```python
from scripts.template_options import template_options
```

```python
template_options( ) -> List[ str ]:
```

Return Drive query templates.

Purpose:
   Expose the supported folder, text, name, and MIME query templates.

Returns:
   List[str]: Supported template identifiers.

### `mode_options.py`

```python
from scripts.mode_options import mode_options
```

```python
mode_options( ) -> List[ str ]:
```

Return retrieval mode options.

Purpose:
   Expose the document and snippet modes accepted by fetch.

Returns:
   List[str]: documents and snippets.

### `fetch.py`

```python
from scripts.fetch import fetch
```

```python
fetch( question: str, folder_id: str='root', results: int=10, template: str='gdrive-query', mime_type: str=None, mode: str='documents' ) -> List[ Document ] | None:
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
   Exception: Raised when validation, retriever construction, or retrieval fails.
