---
name: dify-plugin-dev
description: >
  MUST USE this skill whenever the user is building, developing, debugging, or publishing any Dify plugin — Tool, Model,
  Endpoint, Agent Strategy, Data Source, Trigger, or Bundle. Also trigger when the user mentions Dify extension, custom
  model integration, adding tools to Dify, creating Slack/Discord bots on Dify, webhook handlers, knowledge pipeline
  data sources, workflow triggers, OAuth for Dify tools, third-party signature verification, or anything about the
  Dify Plugin SDK / CLI / dify-plugin / difypkg / manifest.yaml. This skill provides a complete interactive workflow:
  plugin type selection, project scaffolding, manifest validation, code generation patterns, debugging, and Marketplace
  publishing. Trigger on: "Dify plugin", "develop Dify", "Dify tool", "Dify model", "Dify endpoint", "plugin for Dify",
  "make a Dify plugin", "Dify插件", "开发Dify插件", "dify-plugin", "difypkg", "manifest.yaml", or any discussion
  about extending Dify functionality.
---

# Dify Plugin Development Guide

Drive a **5-phase interactive workflow**. Do not dump documentation — ask clarifying questions, use bundled scripts/templates, and point to reference files for deep specs.

## Phase 0: Choose the Plugin Type

Ask: "What problem are you trying to solve?" Then match:

| Goal | Type | Min Dify |
|------|------|----------|
| Call external API (search, email, image gen) | **Tool** | any |
| Add new AI model (LLM, embedding, TTS, STT, rerank, moderation) | **Model** | any |
| Expose HTTP endpoint (webhook, bot, custom API) | **Endpoint** | any |
| Customize agent reasoning (ReAct, CoT, function calling) | **Agent Strategy** | any |
| Import docs into knowledge base (Notion, Drive, web crawl) | **Data Source** | 1.9.0 |
| Trigger workflows from external events (GitHub, email) | **Trigger** | 1.10.0 |
| Package multiple plugins together | **Bundle** | any |

If the user already knows the type, skip ahead.

## Phase 1: Scaffold

Confirm prerequisites: Python 3.12, Dify CLI (`pip install dify-plugin`), Dify instance for testing.

Run `dify plugin init` and guide the user through prompts. Critical: `author` must be their GitHub ID or Marketplace uploads will fail with `plugin_unique_identifier is not valid`.

After init, validate immediately:
```bash
python scripts/manifest_validator.py <plugin-dir>/manifest.yaml
```
This script checks required fields, file existence, label i18n, icon path, and plugin file paths. **Use it after every manifest edit.**

## Phase 2: Configure Manifest

The manifest is the single most common source of packaging failures. Copy the starter template, then customize:
```bash
cp assets/manifest_template.yaml my-plugin/manifest.yaml
```

Hard rules:
- `name`: lowercase, hyphens/underscores only, 1-128 chars
- `author`: GitHub ID (required for Marketplace)
- `label`: must include `en_US`
- `icon`: media → `_assets/` relative; code → absolute project path
- `plugins.*`: absolute project paths; files must exist
- `privacy`: `./privacy.md` or URL. Required for Marketplace.
- `resource.permission`: declare **only** what you use
- `minimum_dify_version`: set for Data Source (1.9.0) or Trigger (1.10.0)

Read `references/manifest.md` for the full schema.

## Phase 3: Implement

### Tool Plugin
Architecture: provider YAML → tool YAML → tool Python → provider Python (credential validation).

Generate starter YAML:
```bash
python scripts/provider_scaffold.py tool my_tool
```

Core pattern:
```python
class MyTool(Tool):
    def _invoke(self, tool_parameters: dict) -> Generator[ToolInvokeMessage]:
        yield self.create_text_message(result)
        yield self.create_json_message({"data": result})
```

Read `references/tool-plugin.md` for parameters, message types, output schemas, and OAuth.

### Model Plugin
Pick the correct base class:
- LLM: `dify_plugin.LargeLanguageModel`
- Embedding: `dify_plugin.TextEmbeddingModel`
- Rerank: `dify_plugin.RerankModel`
- TTS: `dify_plugin.Text2SpeechModel`
- STT: `dify_plugin.Speech2TextModel`
- Moderation: `dify_plugin.ModerationModel`

Required methods: `invoke(...)`, `validate_credentials(...)`, and `get_customizable_model_schema(...)` (only for `customizable-model` configs).

Read `references/model-plugin.md` for entities, streaming, error mapping. Read `references/customizable-model.md` for self-hosted models (Xinference, Ollama, vLLM).

### Endpoint Plugin
Inherit `dify_plugin.Endpoint`. Implement `_invoke(self, r, values, settings)` → return `werkzeug.Response`. Read `references/endpoint.md`.

### Agent Strategy
Inherit `dify_plugin.AgentStrategy`. Build reasoning loops with `self.session.model.llm.invoke()` and `self.session.tool.invoke()`. Read `references/agent-strategy.md`.

### Data Source (>= 1.9.0)
Subtypes: `WebsiteCrawlDatasource`, `OnlineDocumentDatasource`, `OnlineDriveDatasource`. Read `references/datasource.md`.

### Trigger (>= 1.10.0)
Components: `TriggerSubscriptionConstructor`, `Trigger`, `Event`. Read `references/trigger.md`.

## Phase 4: Add Capabilities

**State persistence:** `self.session.storage` (KV, bytes only). Read `references/storage.md`.

**Reverse invocation:** Call platform App/Model/Tool/Node from inside plugin. Read `references/reverse-invocation.md`.

**OAuth:** For user-specific access (Gmail, GitHub). Define `oauth_schema` in provider YAML, implement 3 OAuth methods. Read `references/oauth-tool.md`.

**Logging:**
```python
import logging
from dify_plugin.config.logger_format import plugin_logger_handler
logger = logging.getLogger(__name__)
logger.addHandler(plugin_logger_handler)
```

## Phase 5: Debug, Validate, Publish

### Remote Debug
1. Dify "Plugin Management" → bug icon → copy API Key + Host
2. `.env`: `INSTALL_METHOD=remote`, `REMOTE_INSTALL_HOST=...`, `REMOTE_INSTALL_PORT=5003`, `REMOTE_INSTALL_KEY=...`
3. Run `python -m main`

Read `references/debugging.md` for common errors and fixes.

### Pre-Publish
```bash
python scripts/manifest_validator.py manifest.yaml
dify plugin package . -o my-plugin.difypkg
```

Checklist: `label.en_US` on all fields; `README.md` present; `privacy` set; no hardcoded credentials; remote debug passed; `requirements.txt` pinned.

### Publish
| Method | Best For |
|--------|----------|
| Dify Marketplace | Public plugins, max exposure |
| GitHub Release | Open source, easy versioning |
| Local `.difypkg` | Private/enterprise |

Read `references/publishing.md` for Marketplace guidelines, privacy policy, and review criteria.

### Bundle Packaging
To package multiple plugins as one installable unit:
```bash
dify bundle init
dify bundle append marketplace . --marketplace_pattern=org/plugin:version
dify bundle package ./bundle
```
Read `references/bundle.md`.

### Enterprise Signing
For deployments with `FORCE_VERIFYING_SIGNATURE=true`:
```bash
dify signature generate -f keys
dify signature sign plugin.difypkg -p keys.private.pem
```
Read `references/signature-verification.md`.

## Version Matrix

| Feature | Min Dify | Min SDK |
|---------|----------|---------|
| Tool / Model / Endpoint / Bundle | any | any |
| Agent Strategy | any | any |
| Data Source | 1.9.0 | >=0.5.0,<0.6.0 |
| Trigger | 1.10.0 | any |
| OAuth tools | 1.7.1 | >=0.4.2,<0.5.0 |

## Reference Index

**Core specs:** `manifest.md`, `tool-plugin.md`, `model-plugin.md`, `endpoint.md`

**Advanced:** `customizable-model.md`, `agent-strategy.md`, `datasource.md`, `trigger.md`, `storage.md`, `reverse-invocation.md`, `oauth-tool.md`

**Release:** `debugging.md`, `publishing.md`, `signature-verification.md`, `bundle.md`

**Quick ref:** `cli-cheatsheet.md`

**Full docs index:** https://docs.dify.ai/llms.txt
