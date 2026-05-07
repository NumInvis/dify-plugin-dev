#!/usr/bin/env python3
"""
Dify Provider YAML Scaffold Generator
Usage: python provider_scaffold.py <plugin_type> <provider_name>
Generates a starter provider YAML file for the given plugin type.
"""

import sys

TEMPLATES = {
    "tool": """identity:
  author: {author}
  name: {name}
  label:
    en_US: {name_title}
  description:
    en_US: A tool plugin for {name}
  icon: icon.svg
  tags:
    - utilities

credentials_for_provider:
  api_key:
    type: secret-input
    required: true
    label:
      en_US: API Key
    placeholder:
      en_US: Enter your API key

tools:
  - tools/{name}_action.yaml

extra:
  python:
    source: provider/{name}.py
""",
    "model": """provider: {name}
label:
  en_US: {name_title}
description:
  en_US: {name_title} model provider
icon_small:
  en_US: icon_s_en.svg
icon_large:
  en_US: icon_l_en.svg
background: "#FFFFFF"

supported_model_types:
  - llm

configurate_methods:
  - predefined-model

provider_credential_schema:
  credential_form_schemas:
    - variable: api_key
      label:
        en_US: API Key
      type: secret-input
      required: true
      placeholder:
        en_US: Enter your API key

models:
  llm:
    predefined:
      - "models/llm/*.yaml"
    position: "models/llm/_position.yaml"

extra:
  python:
    provider_source: provider/{name}.py
    model_sources:
      - "models/llm/llm.py"
""",
    "endpoint": """identity:
  author: {author}
  name: {name}
  label:
    en_US: {name_title}
  description:
    en_US: An endpoint plugin for {name}
  icon: icon.svg

credentials_for_provider:
  api_key:
    type: secret-input
    required: true
    label:
      en_US: API Key

endpoints:
  - endpoints/{name}.yaml

extra:
  python:
    provider_source: provider/{name}.py
""",
}


def generate(ptype: str, name: str, author: str = "your-org"):
    template = TEMPLATES.get(ptype)
    if not template:
        print(f"Unknown type: {ptype}. Supported: {list(TEMPLATES.keys())}")
        sys.exit(1)

    output = template.format(
        name=name,
        name_title=name.replace("_", " ").title(),
        author=author,
    )
    print(output)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python provider_scaffold.py <tool|model|endpoint> <provider_name>")
        sys.exit(1)
    generate(sys.argv[1], sys.argv[2])
