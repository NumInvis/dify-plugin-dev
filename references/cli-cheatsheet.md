# CLI & Cheatsheet Reference

## Installing the Dify Plugin CLI

### macOS (Homebrew)
```bash
brew tap langgenius/dify
brew install dify
dify version
```

### macOS ARM (M-series) — Binary
```bash
# Download dify-plugin-darwin-arm64
chmod +x dify-plugin-darwin-arm64
mv dify-plugin-darwin-arm64 dify
sudo mv dify /usr/local/bin/
dify version
```

### macOS Intel — Binary
```bash
chmod +x dify-plugin-darwin-amd64
./dify-plugin-darwin-amd64 version
```

### Linux — Binary
```bash
chmod +x dify-plugin-linux-amd64
./dify-plugin-linux-amd64 version
```

### Python Package
```bash
pip install dify-plugin
# or
uv add dify-plugin
```

## CLI Commands

### Plugin Lifecycle

| Command | Description |
|---------|-------------|
| `dify plugin init` | Scaffold a new plugin project (interactive) |
| `dify plugin package <path>` | Package plugin into `.difypkg` |
| `dify plugin package . -o custom.difypkg` | Package with custom output name |
| `dify plugin verify <path>` | Validate manifest and structure |

### Bundle Lifecycle

| Command | Description |
|---------|-------------|
| `dify bundle init` | Scaffold a new bundle project |
| `dify bundle append marketplace . --marketplace_pattern=org/plugin:version` | Add Marketplace dependency |
| `dify bundle append github . --repo_pattern=org/repo:release/asset.difypkg` | Add GitHub release dependency |
| `dify bundle append package . --package_path=./plugin.difypkg` | Add local package dependency |
| `dify bundle package <path>` | Package bundle into `.difybndl` |

## Plugin Templates Available

When running `dify plugin init`, you can select:

- `tool` — Tool provider plugin
- `agent-strategy` — Custom agent reasoning strategy
- `llm` — LLM model provider
- `text-embedding` — Text embedding model provider
- `rerank` — Rerank model provider
- `tts` — Text-to-speech model provider
- `speech2text` — Speech-to-text model provider
- `moderation` — Content moderation model provider
- `extension` — Simple HTTP endpoint extension
- `datasource` — Knowledge pipeline data source (requires Dify >= 1.9.0)
- `trigger` — Webhook-based workflow trigger (requires Dify >= 1.10.0)

## Development Environment

### Required Versions
- Python: **3.12**
- Dify Plugin SDK: `dify-plugin>=0.5.0,<0.6.0` (for datasource plugins)
- Minimum Dify version: `1.9.0` (for datasource plugins), `1.10.0` (for trigger plugins)

### .env File for Remote Debug
```bash
INSTALL_METHOD=remote
REMOTE_INSTALL_HOST=debug-plugin.dify.dev
REMOTE_INSTALL_PORT=5003
REMOTE_INSTALL_KEY=********-****-****-****-************
```

### Running the Plugin
```bash
cd your-plugin/
pip install -r requirements.txt
python -m main
```

## Tool Label Categories

Use these tags in provider YAML (`identity.tags`):

```python
SEARCH = "search"
IMAGE = "image"
VIDEOS = "videos"
WEATHER = "weather"
FINANCE = "finance"
DESIGN = "design"
TRAVEL = "travel"
SOCIAL = "social"
NEWS = "news"
MEDICAL = "medical"
PRODUCTIVITY = "productivity"
EDUCATION = "education"
BUSINESS = "business"
ENTERTAINMENT = "entertainment"
UTILITIES = "utilities"
OTHER = "other"
```

## Common File Paths

| File | Path Rule |
|------|-----------|
| Icon | `_assets/icon.svg` (media → relative) |
| Provider YAML | `provider/my_provider.yaml` (code → absolute project path) |
| Tool YAML | `tools/my_tool.yaml` |
| Tool Python | `tools/my_tool.py` |
| Model YAML | `models/llm/gpt-4.yaml` |
| Model Python | `models/llm/llm.py` |
| Endpoint YAML | `endpoints/my_endpoint.yaml` |
| Endpoint Python | `endpoints/my_endpoint.py` |
| README | `README.md` (required) |
| Multilingual README | `readme/README_zh_Hans.md` |
| Privacy Policy | `privacy.md` or URL |
