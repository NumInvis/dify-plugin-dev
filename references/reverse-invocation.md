# Reverse Invocation Reference

Plugins can call back into the Dify platform to access apps, models, tools, and workflow nodes.

## Available Modules

| Module | Entry Point | Capabilities |
|--------|-------------|--------------|
| **App** | `self.session.app` | Chat, Workflow, Completion interfaces |
| **Model** | `self.session.model` | LLM, Embedding, Rerank, TTS, STT, Moderation, Summary |
| **Tool** | `self.session.tool` | Built-in tools, workflow-as-tool, custom tools |
| **Node** | `self.session.node` | ParameterExtractor, QuestionClassifier |

---

## App Reverse Invocation

### Chat Interface (Chatbot / Agent / Chatflow)

```python
response = self.session.app.chat.invoke(
    app_id="your-app-id",
    inputs={"query": "Hello"},
    response_mode="streaming",  # or "blocking"
    conversation_id="",
    files=[],
)

# Streaming
for chunk in response:
    print(chunk)

# Blocking
print(response)
```

### Workflow Interface

```python
response = self.session.app.workflow.invoke(
    app_id="your-app-id",
    inputs={"input_var": "value"},
    response_mode="streaming",
    files=[],
)
```

### Completion Interface

```python
response = self.session.app.completion.invoke(
    app_id="your-app-id",
    inputs={"prompt": "Write a poem"},
    response_mode="blocking",
    files=[],
)
```

**Note:** Plugins can only access apps within the same workspace.

---

## Model Reverse Invocation

### LLM

```python
from dify_plugin.entities.model.llm import LLMModelConfig
from dify_plugin.entities.model.message import UserPromptMessage

chunks = self.session.model.llm.invoke(
    model_config=LLMModelConfig(
        provider="langgenius/openai/openai",
        model="gpt-4",
        completion_params={"temperature": 0.7},
    ),
    prompt_messages=[UserPromptMessage(content="Hello")],
    tools=[],
    stop=[],
    stream=True,
)

for chunk in chunks:
    print(chunk.delta.message.content)
```

### Text Embedding

```python
result = self.session.model.text_embedding.invoke(
    model_config={...},
    texts=["text1", "text2"],
)
print(result.embeddings)
```

### Rerank

```python
result = self.session.model.rerank.invoke(
    model_config={...},
    query="query",
    docs=["doc1", "doc2"],
    score_threshold=0.5,
    top_n=3,
)
```

### TTS

```python
audio = self.session.model.tts.invoke(
    model_config={...},
    text="Hello world",
    voice="alloy",
)
```

### Speech2Text

```python
text = self.session.model.speech2text.invoke(
    model_config={...},
    file=audio_bytes,
)
```

### Moderation

```python
is_harmful = self.session.model.moderation.invoke(
    model_config={...},
    text="content to check",
)
```

### Summary

```python
summary = self.session.model.summary.invoke(
    model_config={...},
    text="long text to summarize",
)
```

---

## Tool Reverse Invocation

### Built-in Tool

```python
from dify_plugin.entities.tool import ToolProviderType

responses = self.session.tool.invoke(
    provider_type=ToolProviderType.BUILT_IN,
    provider="langgenius/google",
    tool_name="google_search",
    parameters={"query": "Dify plugin"},
)

for resp in responses:
    if resp.type == ToolInvokeMessage.MessageType.TEXT:
        print(resp.message.text)
    elif resp.type == ToolInvokeMessage.MessageType.JSON:
        print(resp.message.json_object)
```

### Workflow as Tool

```python
responses = self.session.tool.invoke(
    provider_type=ToolProviderType.WORKFLOW,
    provider="workflow-app-id",
    tool_name="my_workflow",
    parameters={"input": "value"},
)
```

### Custom Tool

```python
responses = self.session.tool.invoke(
    provider_type=ToolProviderType.CUSTOM,
    provider="custom-tool-provider",
    tool_name="my_custom_tool",
    parameters={},
)
```

---

## Node Reverse Invocation

### ParameterExtractor

```python
result = self.session.node.parameter_extractor.invoke(
    model_config={...},
    text="user input text",
    parameters=[
        {"name": "location", "type": "string", "description": "Extract location"},
        {"name": "date", "type": "string", "description": "Extract date"},
    ],
)
print(result.variables)  # {"location": "Beijing", "date": "2024-07-01"}
```

### QuestionClassifier

```python
result = self.session.node.question_classifier.invoke(
    model_config={...},
    text="user input text",
    classes=[
        {"name": "greeting", "description": "User says hello"},
        {"name": "question", "description": "User asks a question"},
    ],
)
print(result.class_name)  # "greeting"
```

---

## Best Practices

1. **Reuse platform capabilities** instead of re-implementing model calling logic
2. **Handle streaming properly** — consume generators completely to avoid resource leaks
3. **Check response types** — reverse invocation returns structured messages, not raw strings
4. **Respect workspace boundaries** — only access resources within the current workspace
5. **Cache model configs** if making repeated calls to avoid repeated schema lookups
