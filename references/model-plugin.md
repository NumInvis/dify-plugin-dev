# Model Plugin Reference

Model plugins integrate AI model providers (LLM, embedding, rerank, TTS, STT, moderation) into Dify.

## Provider YAML Schema

```yaml
identity:
  author: your-org
  name: openai
  label:
    en_US: OpenAI
  description:
    en_US: OpenAI models
  icon: icon.svg
model_credential_schema:
  credential_form_schemas:
    - variable: api_key
      label:
        en_US: API Key
      type: secret-input
      required: true
provider_credential_schema:
  credential_form_schemas:
    - variable: api_key
      label:
        en_US: API Key
      type: secret-input
      required: true
models:
  llm:
    - name: gpt-4
      label:
        en_US: GPT-4
      model_type: llm
      features:
        - agent-thought
      model_properties:
        context_size: 8192
      parameter_rules:
        - name: temperature
          use_template: temperature
        - name: max_tokens
          use_template: max_tokens
          default: 512
          min: 1
          max: 8192
      pricing:
        input: "0.03"
        output: "0.06"
        unit: "0.000001"
        currency: USD
  text_embedding:
    - name: text-embedding-3-small
      label:
        en_US: text-embedding-3-small
      model_type: text-embedding
      model_properties:
        context_size: 8192
        max_chunks: 32
  text2speech:
    - name: tts-1
      label:
        en_US: TTS-1
      model_type: tts
      model_properties:
        default_voice: alloy
        word_limit: 4096
        max_workers: 5
```

## Base Classes & Required Methods

### LLM — `LargeLanguageModel`

```python
from dify_plugin import LargeLanguageModel
from dify_plugin.entities.model.message import (
    PromptMessage, UserPromptMessage, AssistantPromptMessage,
    SystemPromptMessage, ToolPromptMessage
)
from dify_plugin.entities.model.llm import LLMResult, LLMResultChunk

class MyLLM(LargeLanguageModel):
    def invoke(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[dict] | None = None,
        stop: list[str] | None = None,
        stream: bool = True,
        user: str | None = None,
    ) -> LLMResult | Generator[LLMResultChunk, None, None]:
        """Core inference method. Returns generator when stream=True."""
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        """Validate API key by making a test call."""
        pass
    
    def get_customizable_model_schema(
        self, model: str, credentials: dict
    ) -> AIModelEntity:
        """Return dynamic model schema for fetch-from-remote providers."""
        pass
```

### Text Embedding — `TextEmbeddingModel`

```python
from dify_plugin import TextEmbeddingModel
from dify_plugin.entities.model.text_embedding import TextEmbeddingResult

class MyEmbedding(TextEmbeddingModel):
    def invoke(
        self, model: str, credentials: dict,
        texts: list[str], user: str | None = None
    ) -> TextEmbeddingResult:
        pass
    
    def get_num_tokens(self, model: str, credentials: dict, texts: list[str]) -> int:
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        pass
```

### Rerank — `RerankModel`

```python
from dify_plugin import RerankModel
from dify_plugin.entities.model.rerank import RerankResult

class MyRerank(RerankModel):
    def invoke(
        self, model: str, credentials: dict,
        query: str, docs: list[str], score_threshold: float | None,
        top_n: int | None, user: str | None = None
    ) -> RerankResult:
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        pass
```

### Speech2Text — `Speech2TextModel`

```python
from dify_plugin import Speech2TextModel

class MySTT(Speech2TextModel):
    def invoke(
        self, model: str, credentials: dict,
        file: bytes, user: str | None = None
    ) -> str:
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        pass
```

### Text2Speech — `Text2SpeechModel`

```python
from dify_plugin import Text2SpeechModel

class MyTTS(Text2SpeechModel):
    def invoke(
        self, model: str, credentials: dict,
        text: str, voice: str, user: str | None = None
    ) -> bytes | Generator[bytes, None, None]:
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        pass
```

### Moderation — `ModerationModel`

```python
from dify_plugin import ModerationModel

class MyModeration(ModerationModel):
    def invoke(
        self, model: str, credentials: dict,
        text: str, user: str | None = None
    ) -> bool:
        """Return True if content is harmful."""
        pass
    
    def validate_credentials(self, model: str, credentials: dict) -> None:
        pass
```

## Key Entities

### PromptMessage Hierarchy

```
PromptMessage (abstract)
├── SystemPromptMessage
├── UserPromptMessage
├── AssistantPromptMessage  (has tool_calls)
└── ToolPromptMessage       (has tool_call_id)
```

Content supports multimodal:
```python
# Text only
UserPromptMessage(content="Hello")

# Multimodal (text + images)
UserPromptMessage(content=[
    TextPromptMessageContent(data="Describe this image"),
    ImagePromptMessageContent(data="https://example.com/img.jpg"),
    ImagePromptMessageContent(data="base64encodedstring..."),
])
```

Image `detail` levels: `low` (default), `high`.

### LLMResult & Streaming

Non-streaming:
```python
return LLMResult(
    model="gpt-4",
    prompt_messages=prompt_messages,
    message=AssistantPromptMessage(content="Hello!"),
    usage=LLMUsage(
        prompt_tokens=10,
        completion_tokens=5,
        total_tokens=15,
        prompt_price=Decimal("0.00003"),
        completion_price=Decimal("0.00006"),
        total_price=Decimal("0.00009"),
        currency="USD",
        latency=1.2,
    ),
)
```

Streaming:
```python
yield LLMResultChunk(
    model="gpt-4",
    prompt_messages=prompt_messages,
    delta=LLMResultChunkDelta(
        index=0,
        message=AssistantPromptMessage(content="Hello"),
    ),
)
# Final chunk includes usage and finish_reason
yield LLMResultChunk(
    model="gpt-4",
    delta=LLMResultChunkDelta(
        index=1,
        message=AssistantPromptMessage(content="!"),
        usage=LLMUsage(...),
        finish_reason="stop",
    ),
)
```

### Parameter Rule Templates

Use built-in templates for common parameters:

```yaml
parameter_rules:
  - name: temperature
    use_template: temperature
  - name: top_p
    use_template: top_p
  - name: frequency_penalty
    use_template: frequency_penalty
  - name: presence_penalty
    use_template: presence_penalty
  - name: max_tokens
    use_template: max_tokens
```

You can override any field:
```yaml
parameter_rules:
  - name: max_tokens
    use_template: max_tokens
    default: 2048        # Override default
    min: 1
    max: 4096
```

## Configuration Methods

| Method | Description |
|--------|-------------|
| `predefined-model` | User configures provider credentials once; all predefined models are available |
| `fetch-from-remote` | Models are fetched dynamically using provider credentials |

For `fetch-from-remote`, implement `get_customizable_model_schema()` to return the dynamic model list.

## Error Mapping

Map provider errors to Dify error types:

```python
from dify_plugin.errors.model import (
    InvokeServerUnavailableError,
    InvokeRateLimitError,
    InvokeAuthorizationError,
    InvokeBadRequestError,
)

def _handle_error(self, e: Exception):
    if isinstance(e, requests.exceptions.HTTPError):
        if e.response.status_code == 429:
            raise InvokeRateLimitError(str(e))
        elif e.response.status_code in (401, 403):
            raise InvokeAuthorizationError(str(e))
        elif e.response.status_code == 400:
            raise InvokeBadRequestError(str(e))
    raise InvokeServerUnavailableError(str(e))
```

## Model Features

| Feature | Description |
|---------|-------------|
| `agent-thought` | Model supports reasoning / tool calling (typically 70B+) |
| `vision` | Model supports image input |
| `tool-call` | Model supports function calling |
| `stream-tool-call` | Model supports streaming function calling |
