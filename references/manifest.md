# Manifest Reference

The `manifest.yaml` file defines the fundamental metadata of a Dify plugin. It must conform to YAML specification. Incorrect formatting will cause parsing and packaging to fail.

## Example

```yaml
version: 0.0.1
type: "plugin"
author: "your-org"
name: "my-plugin"
label:
  en_US: "My Plugin"
  zh_Hans: "我的插件"
created_at: "2024-07-12T08:03:44.658609186Z"
icon: "icon.svg"
resource:
  memory: 1048576
  permission:
    tool:
      enabled: true
    model:
      enabled: true
      llm: true
    endpoint:
      enabled: true
    app:
      enabled: true
    storage:
      enabled: true
      size: 1048576
plugins:
  tools:
    - "provider/my_tool.yaml"
  models:
    - "provider/my_model.yaml"
  endpoints:
    - "provider/my_endpoint.yaml"
meta:
  version: 0.0.1
  arch:
    - "amd64"
    - "arm64"
  runner:
    language: "python"
    version: "3.12"
    entrypoint: "main"
privacy: "./privacy.md"
```

## Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | Yes | Plugin version, e.g. `0.0.1` |
| `type` | string | Yes | Currently only `plugin`. Future: `bundle` |
| `author` | string | Yes | Marketplace organization name |
| `name` | string | Yes | Unique plugin identifier |
| `label` | I18nObject | Yes | Display name in supported languages |
| `created_at` | ISO datetime | Yes | Creation time; must not be in the future for Marketplace |
| `icon` | string | Yes | Icon path. For media, use `_assets/` relative path. For code, use absolute project path. |
| `resource` | object | Yes | Resource declarations |
| `resource.memory` | int | Yes | Max memory in bytes (affects AWS Lambda on SaaS) |
| `resource.permission` | object | Yes | Capability permissions |
| `plugins` | object | Yes | Lists of provider YAML files by type |
| `meta` | object | Yes | Plugin metadata |
| `meta.version` | string | Yes | Manifest format version (`0.0.1`) |
| `meta.arch` | string[] | Yes | Supported architectures: `amd64`, `arm64` |
| `meta.runner` | object | Yes | Runtime configuration |
| `meta.runner.language` | string | Yes | `python` |
| `meta.runner.version` | string | Yes | Python version, e.g. `3.12` |
| `meta.runner.entrypoint` | string | Yes | Entrypoint module name (`main`) |
| `privacy` | string | Yes* | Path or URL to privacy policy. Required for Marketplace. |

## Permission Details

Each permission block controls what the plugin can access:

```yaml
resource:
  permission:
    tool:
      enabled: true          # Can declare tools
    model:
      enabled: true          # Can declare models
      llm: true              # Can use LLM features
      text_embedding: true   # Can use embedding features
      speech2text: true      # Can use speech-to-text
      text2speech: true      # Can use text-to-speech
      rerank: true           # Can use rerank
      moderation: true       # Can use moderation
    endpoint:
      enabled: true          # Can declare endpoints
    app:
      enabled: true          # Can reverse-invoke apps
    storage:
      enabled: true          # Can use KV storage
      size: 1048576          # Max storage in bytes
```

Only declare permissions you actually use. Over-declaring may cause review delays for Marketplace.

## Plugins Section

Each type supports ONE provider file currently:

```yaml
plugins:
  tools:
    - "provider/google_search.yaml"
  models:
    - "provider/openai.yaml"
  endpoints:
    - "provider/slack_bot.yaml"
  agent_strategies:
    - "provider/my_strategy.yaml"
  datasources:
    - "provider/my_source.yaml"
  triggers:
    - "provider/my_trigger.yaml"
```

Paths must be absolute within the project (e.g. `provider/xxx.yaml`). The file must exist or packaging fails.

## Path Rules

- **Media files** (icons, images, videos): place in `_assets/` and reference with relative paths like `icon.svg`
- **Text/code files** (`.py`, `.yaml`): use absolute project paths like `provider/my_tool.yaml`
