# Customizable Model Integration

Customizable models are user-deployed or self-hosted models (e.g. via Xinference, Ollama, vLLM). Unlike predefined models, the user configures each model instance individually.

## Key Differences from Predefined Models

| Aspect | Predefined Model | Customizable Model |
|--------|-----------------|-------------------|
| Config method | `configurate_methods: [predefined-model]` | `configurate_methods: [customizable-model]` |
| Model list | Fixed in YAML files | Dynamically defined by user |
| Credentials | Provider-level only | Provider-level + model-level |
| Schema | Static YAML | Dynamic via `get_customizable_model_schema()` |

## Provider YAML for Customizable Models

```yaml
provider: xinference
label:
  en_US: Xorbits Inference
icon_small:
  en_US: icon_s_en.svg
icon_large:
  en_US: icon_l_en.svg
help:
  title:
    en_US: How to deploy Xinference
  url:
    en_US: https://github.com/xorbitsai/inference

supported_model_types:
  - llm
  - text-embedding
  - rerank

configurate_methods:
  - customizable-model

provider_credential_schema:
  credential_form_schemas:
    - variable: server_url
      label:
        en_US: Server URL
      type: text-input
      required: true
      placeholder:
        en_US: https://your-xinference-endpoint

model_credential_schema:
  credential_form_schemas:
    - variable: model_uid
      label:
        en_US: Model UID
      type: text-input
      required: true
      placeholder:
        en_US: Enter the model UID from Xinference

models:
  llm:
    position: models/llm/_position.yaml
  text_embedding:
    position: models/text_embedding/_position.yaml
  rerank:
    position: models/rerank/_position.yaml

extra:
  python:
    provider_source: provider/xinference.py
    model_sources:
      - models/llm/llm.py
      - models/text_embedding/text_embedding.py
      - models/rerank/rerank.py
```

## Provider Code

For custom-only providers, `validate_provider_credentials` can be a no-op because validation happens at the model level:

```python
from dify_plugin import ModelProvider

class XinferenceProvider(ModelProvider):
    def validate_provider_credentials(self, credentials: dict) -> None:
        """Validation happens per-model via validate_credentials."""
        pass
```

## Dynamic Model Schema

Implement `get_customizable_model_schema()` to define parameters dynamically:

```python
from dify_plugin import LargeLanguageModel
from dify_plugin.entities.model import (
    AIModelEntity, FetchFrom, ModelType, ParameterRule, ParameterType,
    I18nObject, ModelPropertyKey,
)

class XinferenceLLM(LargeLanguageModel):
    def get_customizable_model_schema(
        self, model: str, credentials: dict
    ) -> AIModelEntity | None:
        rules = [
            ParameterRule(
                name="temperature",
                type=ParameterType.FLOAT,
                use_template="temperature",
                label=I18nObject(en_US="Temperature", zh_Hans="温度"),
            ),
            ParameterRule(
                name="top_p",
                type=ParameterType.FLOAT,
                use_template="top_p",
                label=I18nObject(en_US="Top P", zh_Hans="Top P"),
            ),
            ParameterRule(
                name="max_tokens",
                type=ParameterType.INT,
                use_template="max_tokens",
                min=1,
                default=512,
                label=I18nObject(en_US="Max Tokens", zh_Hans="最大生成长度"),
            ),
        ]

        # Conditionally add model-specific parameters
        if model == "special-model":
            rules.append(
                ParameterRule(
                    name="top_k",
                    type=ParameterType.INT,
                    use_template="top_k",
                    min=1,
                    default=50,
                    label=I18nObject(en_US="Top K", zh_Hans="Top K"),
                )
            )

        return AIModelEntity(
            model=model,
            label=I18nObject(en_US=model),
            fetch_from=FetchFrom.CUSTOMIZABLE_MODEL,
            model_type=ModelType.LLM,
            model_properties={ModelPropertyKey.MODE: ModelType.LLM},
            parameter_rules=rules,
        )
```

## Token Counting

If the model API does not expose token counts, return 0 or use GPT-2 approximation:

```python
def get_num_tokens(self, model, credentials, prompt_messages, tools=None):
    # Option 1: return 0 if API doesn't support it
    return 0

    # Option 2: use GPT-2 approximation from base class
    # text = "... concatenate all message contents ..."
    # return self._get_num_tokens_by_gpt2(text)
```

## Error Mapping

Map vendor-specific errors to Dify unified errors:

```python
@property
def _invoke_error_mapping(self) -> dict[type[InvokeError], list[type[Exception]]]:
    return {
        InvokeConnectionError: [requests.exceptions.ConnectionError],
        InvokeServerUnavailableError: [requests.exceptions.Timeout],
        InvokeRateLimitError: [requests.exceptions.HTTPError],  # when status == 429
        InvokeAuthorizationError: [requests.exceptions.HTTPError],  # 401/403
        InvokeBadRequestError: [requests.exceptions.HTTPError],  # 400
    }
```

## Complete Inference Pattern

```python
def _invoke(self, model, credentials, prompt_messages, model_parameters,
            tools=None, stop=None, stream=True, user=None):
    if stream:
        return self._handle_streaming(model, credentials, prompt_messages, model_parameters, tools, stop)
    return self._handle_sync(model, credentials, prompt_messages, model_parameters, tools, stop)

def _handle_streaming(self, ...):
    response = self._call_api(...)
    for chunk in response:
        yield LLMResultChunk(...)

def _handle_sync(self, ...):
    response = self._call_api(...)
    return LLMResult(...)
```
