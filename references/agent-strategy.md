# Agent Strategy Plugin Reference

Agent Strategy plugins let you implement custom agent reasoning and decision-making strategies (Function Calling, ReAct, ToT, CoT, etc.).

## Architecture

Inherit from `AgentStrategy` and implement `_invoke`. You receive:
- `model`: The LLM configuration to use
- `tools`: Available tools the agent can call
- `query`: The user's input
- `maximum_iterations`: Max reasoning loops

## Implementation Example

```python
import json
import time
from collections.abc import Generator
from typing import Any, cast

from dify_plugin.entities.agent import AgentInvokeMessage
from dify_plugin.entities.model.llm import LLMModelConfig, LLMResult, LLMResultChunk
from dify_plugin.entities.model.message import PromptMessageTool, UserPromptMessage
from dify_plugin.entities.tool import ToolInvokeMessage, ToolParameter, ToolProviderType
from dify_plugin.interfaces.agent import AgentModelConfig, AgentStrategy, ToolEntity
from pydantic import BaseModel

class BasicParams(BaseModel):
    maximum_iterations: int
    model: AgentModelConfig
    tools: list[ToolEntity]
    query: str

class BasicAgentStrategy(AgentStrategy):
    def _invoke(self, parameters: dict[str, Any]) -> Generator[AgentInvokeMessage]:
        params = BasicParams(**parameters)
        
        # Create a log message for the reasoning round
        round_log = self.create_log_message(
            label="Function Call Round 1",
            data={},
            metadata={},
        )
        yield round_log
        
        # Log model invocation start
        model_started = time.perf_counter()
        model_log = self.create_log_message(
            label=f"{params.model.model} Thought",
            data={},
            metadata={"start_at": model_started, "provider": params.model.provider},
            status=ToolInvokeMessage.LogMessage.LogStatus.START,
            parent=round_log,
        )
        yield model_log
        
        # Invoke LLM with tools
        chunks = self.session.model.llm.invoke(
            model_config=LLMModelConfig(**params.model.model_dump(mode="json")),
            prompt_messages=[UserPromptMessage(content=params.query)],
            tools=[self._convert_tool(t) for t in params.tools],
            stop=params.model.completion_params.get("stop", []) if params.model.completion_params else [],
            stream=True,
        )
        
        response = ""
        tool_calls = []
        for chunk in chunks:
            if self.check_tool_calls(chunk):
                tool_calls = self.extract_tool_calls(chunk)
            if chunk.delta.message and chunk.delta.message.content:
                response += str(chunk.delta.message.content)
        
        # Finish model log
        yield self.finish_log_message(
            log=model_log,
            data={"output": response, "tool_name": "...", "tool_input": "..."},
            metadata={
                "started_at": model_started,
                "finished_at": time.perf_counter(),
                "elapsed_time": time.perf_counter() - model_started,
            },
        )
        
        yield self.create_text_message(text=response)
        
        # Execute tool calls
        for tool_call_id, tool_call_name, tool_call_args in tool_calls:
            tool_instance = {t.identity.name: t for t in params.tools}.get(tool_call_name)
            if tool_instance:
                responses = self.session.tool.invoke(
                    provider_type=ToolProviderType.BUILT_IN,
                    provider=tool_instance.identity.provider,
                    tool_name=tool_instance.identity.name,
                    parameters={**tool_instance.runtime_parameters, **tool_call_args},
                )
                result = ""
                for resp in responses:
                    if resp.type == ToolInvokeMessage.MessageType.TEXT:
                        result += cast(ToolInvokeMessage.TextMessage, resp.message).text
                    elif resp.type == ToolInvokeMessage.MessageType.JSON:
                        result += json.dumps(
                            cast(ToolInvokeMessage.JsonMessage, resp.message).json_object,
                            ensure_ascii=False,
                        )
                yield self.create_text_message(result)

    def _convert_tool(self, tool: ToolEntity) -> PromptMessageTool:
        message_tool = PromptMessageTool(
            name=tool.identity.name,
            description=tool.description.llm if tool.description else "",
            parameters={"type": "object", "properties": {}, "required": []},
        )
        for param in tool.parameters:
            if param.form != ToolParameter.ToolParameterForm.LLM:
                continue
            if param.type in {ToolParameter.ToolParameterType.FILE, ToolParameter.ToolParameterType.FILES}:
                continue
            message_tool.parameters["properties"][param.name] = {
                "type": param.type,
                "description": param.llm_description or "",
            }
            if param.type == ToolParameter.ToolParameterType.SELECT and param.options:
                message_tool.parameters["properties"][param.name]["enum"] = [
                    o.value for o in param.options
                ]
            if param.required:
                message_tool.parameters["required"].append(param.name)
        return message_tool

    def check_tool_calls(self, chunk: LLMResultChunk) -> bool:
        return bool(chunk.delta.message.tool_calls)

    def extract_tool_calls(self, chunk: LLMResultChunk) -> list[tuple[str, str, dict[str, Any]]]:
        return [
            (tc.id, tc.function.name, json.loads(tc.function.arguments) if tc.function.arguments else {})
            for tc in chunk.delta.message.tool_calls
        ]
```

## Key APIs

| Method | Purpose |
|--------|---------|
| `self.create_log_message(...)` | Emit structured log for the agent UI |
| `self.finish_log_message(...)` | Complete a log entry |
| `self.create_text_message(...)` | Return text to the user |
| `self.session.model.llm.invoke(...)` | Call platform LLM |
| `self.session.tool.invoke(...)` | Call platform tools |

## LogMessage Status

- `START` — operation beginning
- `SUCCESS` — operation completed successfully
- `ERROR` — operation failed
