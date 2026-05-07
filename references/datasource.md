# Data Source Plugin Reference

Data Source plugins (Dify >= 1.9.0) serve as document sources and the starting point of knowledge pipelines.

## Prerequisites

- Dify >= 1.9.0
- SDK: `dify-plugin>=0.5.0,<0.6.0`
- Set `minimum_dify_version: 1.9.0` in `manifest.yaml`

## Plugin Types

| Type | Parent Class | Examples |
|------|-------------|----------|
| `website_crawl` | `WebsiteCrawlDatasource` | Jina Reader, FireCrawl |
| `online_document` | `OnlineDocumentDatasource` | Notion, Confluence, GitHub |
| `online_drive` | `OnlineDriveDatasource` | OneDrive, Google Drive, AWS S3 |

## Project Structure

```
├── _assets/icon.svg
├── datasources/
│   ├── your_datasource.py
│   └── your_datasource.yaml
├── main.py
├── manifest.yaml
├── PRIVACY.md
├── provider/
│   ├── your_datasource.py
│   └── your_datasource.yaml
├── README.md
└── requirements.txt
```

## Provider YAML

```yaml
identity:
  author: your-org
  name: notion
  label:
    en_US: Notion
provider_type: online_document  # or online_drive, website_crawl
datasources:
  - datasources/notion.yaml
```

## Authentication

### API Key Mode

Same as tool plugins — inherit from `DatasourceProvider`:

```python
from dify_plugin import DatasourceProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

class NotionProvider(DatasourceProvider):
    def _validate_credentials(self, credentials: Mapping[str, Any]) -> None:
        try:
            # Validate API key
            pass
        except Exception as e:
            raise ToolProviderCredentialValidationError(str(e))
```

### OAuth Mode

Return `DatasourceOAuthCredentials` with user display info:

```python
from dify_plugin.entities.datasource import DatasourceOAuthCredentials

class NotionProvider(DatasourceProvider):
    def _oauth_get_credentials(self, redirect_uri, system_credentials, request):
        # Exchange code for token
        return DatasourceOAuthCredentials(
            name="User Name",
            avatar_url="https://...",
            expires_at=1893456000,
            credentials={"access_token": "..."},
        )
    
    def _oauth_refresh_credentials(self, redirect_uri, system_credentials, credentials):
        return DatasourceOAuthCredentials(...)
```

## Website Crawl

Output schema MUST return four fields:

```yaml
output_schema:
  type: object
  properties:
    source_url: { type: string, description: "the source url" }
    content: { type: string, description: "the content" }
    title: { type: string, description: "the title" }
    description: { type: string, description: "the description" }
```

Implementation:

```python
from dify_plugin import WebsiteCrawlDatasource
from dify_plugin.entities.datasource import WebSiteInfo, WebSiteInfoDetail

class MyCrawler(WebsiteCrawlDatasource):
    def _get_website_crawl(self, datasource_parameters: dict[str, Any]):
        crawl_res = WebSiteInfo(web_info_list=[], status="processing", total=0, completed=0)
        yield self.create_crawl_message(crawl_res)
        
        # ... crawling logic ...
        
        crawl_res.status = "completed"
        crawl_res.web_info_list = [WebSiteInfoDetail(title="...", source_url="...", description="...", content="...")]
        crawl_res.total = 1
        crawl_res.completed = 1
        yield self.create_crawl_message(crawl_res)
```

Set `status="processing"` to stream partial results; `status="completed"` when done.

## Online Document

Implement `_get_pages` and `_get_content`:

```python
from dify_plugin import OnlineDocumentDatasource
from dify_plugin.entities.datasource import (
    DatasourceGetPagesResponse, OnlineDocumentInfo, OnlineDocumentPage,
    GetOnlineDocumentPageContentRequest, DatasourceMessage,
)

class MyDocSource(OnlineDocumentDatasource):
    def _get_pages(self, datasource_parameters: dict[str, Any]) -> DatasourceGetPagesResponse:
        # Fetch document list from API
        pages = [OnlineDocumentPage(
            page_name="Page 1",
            page_id="123",
            type="page",
            last_edited_time="...",
            parent_id="...",
            page_icon=None,
        )]
        info = OnlineDocumentInfo(
            workspace_name="My Workspace",
            workspace_icon="...",
            workspace_id="ws1",
            pages=pages,
            total=len(pages),
        )
        return DatasourceGetPagesResponse(result=[info])
    
    def _get_content(self, page: GetOnlineDocumentPageContentRequest):
        # Fetch actual content
        yield self.create_variable_message("content", "...")
        yield self.create_variable_message("page_id", page.page_id)
```

## Online Drive

Implement `_browse_files` and `_download_file`:

```python
from dify_plugin import OnlineDriveDatasource
from dify_plugin.entities.datasource import (
    OnlineDriveBrowseFilesRequest, OnlineDriveBrowseFilesResponse,
    OnlineDriveDownloadFileRequest, DatasourceMessage,
    OnlineDriveFile, OnlineDriveFileBucket,
)

class MyDrive(OnlineDriveDatasource):
    def _browse_files(self, request: OnlineDriveBrowseFilesRequest):
        files = [OnlineDriveFile(id="1", name="doc.pdf", size=1024, type="file")]
        return OnlineDriveBrowseFilesResponse(result=[
            OnlineDriveFileBucket(bucket="", files=files, is_truncated=False, next_page_parameters={})
        ])
    
    def _download_file(self, request: OnlineDriveDownloadFileRequest):
        file_content = b"..."
        file_name = "doc.pdf"
        mime_type = self._get_mime_type_from_filename(file_name)
        yield self.create_blob_message(file_content, meta={"file_name": file_name, "mime_type": mime_type})
```

For pagination, set `is_truncated=True` and provide `next_page_parameters`.

## AWS S3 Special Conventions

- `prefix` = file path prefix (e.g. `container1/folder1/`)
- `bucket` = storage bucket name
- `id` = full file path for download (e.g. `container1/folder1/file.txt`)
