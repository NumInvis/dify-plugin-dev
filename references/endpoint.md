# Endpoint Plugin Reference

Endpoint plugins expose HTTP interfaces that external systems can call. They are similar to Service APIs in Dify and Ingress in Kubernetes.

## Use Cases

- Webhook receivers (Slack bots, GitHub webhooks)
- Custom HTTP APIs extending Dify functionality
- Integration bridges for external systems

## Provider YAML

```yaml
identity:
  author: your-org
  name: neko_cat
  label:
    en_US: Neko Cat
  description:
    en_US: A cute cat endpoint
  icon: icon.svg

credentials_for_provider:
  api_key:
    type: secret-input
    required: true
    label:
      en_US: API Key

endpoints:
  - endpoints/neko.yaml

extra:
  python:
    provider_source: provider/neko.py
```

## Endpoint Group YAML

```yaml
settings:
  api_key:
    type: secret-input
    required: true
    label:
      en_US: API Key

endpoints:
  - "/cat"
  - "/cat/<name>"
```

## Endpoint Interface YAML

```yaml
path: "/cat/<name>"
method: GET
extra:
  python:
    source: endpoints/neko.py
```

Supported methods: `HEAD`, `GET`, `POST`, `PUT`, `DELETE`, `OPTIONS`.

Path format follows Werkzeug routing standard.

## Implementation

```python
from typing import Mapping
from werkzeug import Request, Response
from dify_plugin import Endpoint

class NekoEndpoint(Endpoint):
    def _invoke(self, r: Request, values: Mapping, settings: Mapping) -> Response:
        """
        Args:
            r: Werkzeug Request object
            values: Path parameters parsed from URL
            settings: Endpoint group configuration
        Returns:
            Werkzeug Response object (strings are NOT supported directly)
        """
        name = values.get("name", "Neko")
        return Response(f"Hello, {name}!", status=200, content_type="text/plain")
```

## Streaming Response

```python
def generator():
    for i in range(10):
        yield f"data: chunk {i}\n\n"

return Response(generator(), status=200, content_type="text/event-stream")
```

## Important Notes

- Endpoints are instantiated only when called; they are NOT long-running services
- Always return a `werkzeug.Response` object, never raw strings
- Be security-conscious: validate inputs, check signatures for webhooks
- Use reverse invocation (`self.session.app.*`, `self.session.model.*`) to leverage Dify platform capabilities
