# Debugging & Troubleshooting Reference

## Remote Debugging

Remote debug lets you test plugins live in your Dify workspace during development.

### Setup Steps

1. **Get debug credentials from Dify:**
   - Go to "Plugin Management" → click debug icon (bug icon)
   - Copy "API Key" and "Host Address"

2. **Configure `.env`:**
   ```bash
   INSTALL_METHOD=remote
   REMOTE_INSTALL_HOST=debug-plugin.dify.dev
   REMOTE_INSTALL_PORT=5003
   REMOTE_INSTALL_KEY=********-****-****-****-************
   ```

3. **Run the plugin:**
   ```bash
   pip install -r requirements.txt
   python -m main
   ```

4. **Verify in Dify:**
   - Plugin appears in your workspace
   - Other team members can also access it
   - Test all functions before packaging

### Stopping Remote Debug

Simply stop the local `python -m main` process. The plugin will be removed from the workspace.

## Logging

Use the SDK's custom logger handler to output logs:

```python
import logging
from dify_plugin.config.logger_format import plugin_logger_handler

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(plugin_logger_handler)

logger.info("Processing request...")
logger.warning("Rate limit approaching")
logger.error("API call failed: %s", str(e))
```

Log destinations:
- Remote debug stdout (visible in your terminal)
- Plugin daemon container logs (Community Edition only)

## Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `PluginDaemonBadRequestError: plugin_unique_identifier is not valid` | Author field mismatch | Set `author` to your GitHub ID in manifest and provider YAML |
| `plugin verification has been enabled, and the plugin you want to install has a bad signature` | Signature verification blocking unsigned plugins | Set `FORCE_VERIFYING_SIGNATURE=false` in `.env` (CE only, sandbox first) |
| Packaging fails with "file not found" | Path in `plugins:` section doesn't exist | Ensure all referenced YAML files exist at the exact paths |
| Tool parameters not passed correctly | Wrong `form` type or missing `llm_description` | Check `form: llm` vs `form: form`; write detailed `llm_description` |
| Model credentials fail validation | API key incorrect or validation call fails | Test API key independently; ensure `validate_credentials` makes a real API call |
| OAuth redirect fails | `redirect_uri` mismatch | Update OAuth app settings for remote debug vs local install separately |
| Storage data lost | Key not found or wrong encoding | Ensure keys are strings and values are `bytes`; decode with UTF-8 |

## Validation Checklist Before Publishing

- [ ] `manifest.yaml` passes YAML validation
- [ ] All referenced files in `plugins:` section exist
- [ ] `icon` file exists in `_assets/`
- [ ] `README.md` is present and complete
- [ ] `privacy` field points to valid file or URL
- [ ] All `label` fields have at least `en_US`
- [ ] Credentials validation works end-to-end
- [ ] All tools/models/endpoints tested via remote debug
- [ ] Plugin packages successfully: `dify plugin package .`
- [ ] No hardcoded credentials in source code
- [ ] Requirements in `requirements.txt` are pinned to compatible versions
