# Tool Plugin Reference

Tool plugins let you call external APIs and services within Dify workflows.

## Architecture

1. `manifest.yaml` registers the tool provider YAML path
2. Provider YAML defines identity, credentials, and tool schemas
3. Python classes in `tools/` implement the `_invoke` method

## Provider YAML Schema

```yaml
identity:
  author: your-org
  name: google_search
  label:
    en_US: Google Search
    zh_Hans: Google 搜索
  description:
    en_US: Search the web using Google
    zh_Hans: 使用 Google 搜索网络
  icon: icon.svg
credentials_for_provider:
  api_key:
    type: secret-input
    required: true
    label:
      en_US: API Key
    placeholder:
      en_US: Enter your Google API key
tools:
  - name: search
    label:
      en_US: Search
      zh_Hans: 搜索
    description:
      en_US: Perform a Google search
      zh_Hans: 执行 Google 搜索
    parameters:
      - name: query
        type: string
        required: true
        label:
          en_US: Search Query
        human_description:
          en_US: The search terms
        llm_description: The search query string
        form: llm
      - name: num_results
        type: number
        required: false
        default: 10
        label:
          en_US: Number of Results
        form: form
    output_schema:
      type: object
      properties:
        results:
          type: array
          description: List of search results
          items:
            type: object
            properties:
              title:
                type: string
              url:
                type: string
              snippet:
                type: string
```

### Parameter Form Types

| Form | Description |
|------|-------------|
| `llm` | The LLM fills this parameter based on user input |
| `form` | User fills this via the Dify UI form |

### Parameter Types

- `string`
- `number` / `integer`
- `boolean`
- `select` (with `options` array)
- `file` (for file uploads)

## Tool Implementation

```python
from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class SearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        # Get credentials
        api_key = self.runtime.credentials["api_key"]
        
        # Get parameters
        query = tool_parameters.get("query", "")
        num_results = tool_parameters.get("num_results", 10)
        
        # Call external API
        results = self._call_google_search(api_key, query, num_results)
        
        # Return text message
        yield self.create_text_message(f"Found {len(results)} results")
        
        # Return structured JSON
        yield self.create_json_message({"results": results})
    
    def _call_google_search(self, api_key, query, num):
        # Implementation here
        pass
```

## Message Types

All message creation methods are available on `self` (the Tool instance):

| Method | Purpose | Parameters |
|--------|---------|------------|
| `create_text_message(text)` | Plain text output | `text: str` |
| `create_json_message(data)` | Structured JSON | `data: dict` |
| `create_image_message(url)` | Image URL reference | `url: str` |
| `create_link_message(url, title)` | Hyperlink | `url: str`, `title: str` |
| `create_blob_message(blob, meta)` | Binary file data | `blob: bytes`, `meta: dict` |
| `create_variable_message(name, value)` | Workflow variable | `name: str`, `value: Any` |
| `create_stream_message(text)` | Streaming text chunk | `text: str` |

### Blob Message Metadata

```python
yield self.create_blob_message(
    blob=pdf_bytes,
    meta={
        "mime_type": "application/pdf",
        "filename": "report.pdf"
    }
)
```

## Default Output Variables

Every tool output automatically includes three variables in workflows:
- `files` — list of file outputs
- `text` — concatenated text output
- `json` — last JSON message output

Custom output variables (defined in `output_schema`) can be referenced by downstream nodes.

## OAuth for Tool Plugins

Tools can use OAuth for authentication. Define OAuth credentials in the provider YAML:

```yaml
credentials_for_provider:
  client_id:
    type: text-input
    required: true
  client_secret:
    type: secret-input
    required: true
  redirect_uri:
    type: text-input
    required: true
```

Implement the OAuth flow in your tool code using standard Python OAuth libraries.
