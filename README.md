# Dify 插件开发指南

Dify 插件开发完整指南，涵盖插件类型选择、项目脚手架、清单配置、代码生成、调试及发布上架。

## 目录结构

- `SKILL.md` — 技能主定义，包含 5 阶段交互式开发工作流
- `assets/` — 模板文件
  - `manifest_template.yaml` — 插件清单模板
- `scripts/` — 开发辅助脚本
  - `manifest_validator.py` — 清单验证脚本
  - `provider_scaffold.py` — Provider 脚手架生成脚本
- `references/` — 详细参考文档
  - `manifest.md` — 清单完整规范
  - `tool-plugin.md` — Tool 插件开发指南
  - `model-plugin.md` — Model 插件开发指南
  - `customizable-model.md` — 自定义模型配置（Xinference / Ollama / vLLM）
  - `endpoint.md` — Endpoint 插件开发指南
  - `agent-strategy.md` — Agent 策略插件开发指南
  - `datasource.md` — 数据源插件开发指南（>= 1.9.0）
  - `trigger.md` — 触发器插件开发指南（>= 1.10.0）
  - `storage.md` — 状态持久化指南
  - `reverse-invocation.md` — 反向调用指南
  - `oauth-tool.md` — OAuth 集成指南
  - `debugging.md` — 远程调试与常见问题
  - `publishing.md` — 发布上架指南
  - `bundle.md` — Bundle 打包指南
  - `signature-verification.md` — 企业签名验证指南
  - `cli-cheatsheet.md` — CLI 速查表

## 支持插件类型

| 目标 | 类型 | 最低 Dify 版本 |
|------|------|---------------|
| 调用外部 API | Tool | 任意 |
| 接入新 AI 模型 | Model | 任意 |
| 暴露 HTTP 端点 | Endpoint | 任意 |
| 自定义 Agent 推理 | Agent Strategy | 任意 |
| 导入文档到知识库 | Data Source | 1.9.0 |
| 外部事件触发工作流 | Trigger | 1.10.0 |
| 打包多个插件 | Bundle | 任意 |

## 官方文档

- https://docs.dify.ai/llms.txt
