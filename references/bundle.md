# Bundle Plugin Reference

Bundle plugins aggregate multiple plugins into a single package for batch installation.

## Bundle Types

| Type | How It Works |
|------|-------------|
| `Marketplace` | Stores plugin ID + version; downloads from Dify Marketplace on import |
| `GitHub` | Stores repo address + release tag + asset name; downloads from GitHub release |
| `Package` | Embeds plugin packages directly inside the bundle (larger file size) |

## Creating a Bundle

```bash
# Initialize bundle project
dify bundle init

# Follow prompts: name, author, description
```

## Adding Dependencies

### From Marketplace
```bash
dify bundle append marketplace . --marketplace_pattern=langgenius/openai:0.0.1
```
Format: `organization_name/plugin_name:version_number`

### From GitHub
```bash
dify bundle append github . --repo_pattern=langgenius/openai:0.0.1/openai.difypkg
```
Format: `organization_name/repository_name:release/asset_name`

### From Local Package
```bash
dify bundle append package . --package_path=./openai.difypkg
```

## Packaging

```bash
dify bundle package ./bundle
```

Produces `bundle.difybndl` in the current directory.

## Use Cases

- Distribute a suite of related plugins (e.g. "AI Writing Toolkit" with multiple models + tools)
- Enterprise deployments where multiple plugins must be installed together
- Pre-configured starter packs for specific workflows
