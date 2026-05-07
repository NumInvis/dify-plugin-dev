# Trigger Plugin Reference

Trigger plugins (Dify >= 1.10.0) convert third-party webhook events into Dify workflow inputs.

## Core Concepts

- **Subscription**: Registers a webhook endpoint with a third-party service
- **Event**: Processes incoming webhook payloads and transforms them into Dify variables

## Architecture

A trigger plugin has three main components:

1. **Subscription Constructor** — Handles how subscriptions are created (API key, OAuth, paste URL)
2. **Trigger** — Dispatches incoming webhook requests to the correct event handler
3. **Event** — Transforms webhook payload into structured output variables

## Project Structure

```
├── _assets/icon.svg
├── events/
│   └── issues/
│       ├── issues_created.py
│       └── issues_created.yaml
├── main.py
├── manifest.yaml
├── provider/
│   ├── github.py
│   └── github.yaml
├── README.md
├── PRIVACY.md
└── requirements.txt
```

## Provider YAML

```yaml
identity:
  author: your-org
  name: github
  label:
    en_US: GitHub
  description:
    en_US: GitHub webhook trigger
credentials_for_provider:
  webhook_secret:
    type: secret-input
    required: true
    label:
      en_US: Webhook Secret
triggers:
  - provider/github.yaml
```

## Subscription Constructor

Inherit from `TriggerSubscriptionConstructor`:

```python
from typing import Mapping, Any
from dify_plugin import TriggerSubscriptionConstructor
from dify_plugin.entities.trigger import Subscription, UnsubscribeResult, CredentialType

class GitHubSubscriptionConstructor(TriggerSubscriptionConstructor):
    def _validate_api_key(self, credentials: Mapping[str, Any]) -> None:
        # Validate API key
        pass
    
    def _create_subscription(
        self, endpoint: str, parameters: Mapping[str, Any],
        credentials: Mapping[str, Any], credential_type: CredentialType
    ) -> Subscription:
        # Register webhook with GitHub API using endpoint URL
        # Store external webhook ID in properties
        return Subscription(
            expires_at=-1,  # No expiration
            endpoint=endpoint,
            parameters=dict(parameters),
            properties={"webhook_id": "12345", "repo": parameters.get("repository")},
        )
    
    def _delete_subscription(
        self, subscription: Subscription, credentials: Mapping[str, Any],
        credential_type: CredentialType
    ) -> UnsubscribeResult:
        # Delete webhook from GitHub
        return UnsubscribeResult(success=True)
    
    def _refresh_subscription(
        self, subscription: Subscription, credentials: Mapping[str, Any],
        credential_type: CredentialType
    ) -> Subscription:
        # GitHub webhooks don't expire
        subscription.expires_at = -1
        return subscription
```

## Trigger Dispatcher

Inherit from `Trigger`:

```python
from werkzeug import Request
from dify_plugin import Trigger
from dify_plugin.entities.trigger import EventDispatch, Subscription

class GitHubTrigger(Trigger):
    def _dispatch_event(self, subscription: Subscription, request: Request) -> EventDispatch:
        # 1. Validate webhook signature using subscription.properties
        # 2. Parse event type from headers (e.g. X-GitHub-Event)
        # 3. Extract payload
        event_type = request.headers.get("X-GitHub-Event")
        return EventDispatch(
            events=[event_type],  # Can dispatch to multiple events
            response={"status": "ok"},
        )
```

## Event Handler

Inherit from `Event`:

```python
from werkzeug import Request
from typing import Mapping, Any
from dify_plugin import Event
from dify_plugin.entities.trigger import Variables
from dify_plugin.errors.trigger import EventIgnoreError

class IssueCreatedEvent(Event):
    def _on_event(self, request: Request, parameters: Mapping[str, Any], payload: Mapping[str, Any]) -> Variables:
        # Filter by parameters
        if parameters.get("label") and parameters["label"] not in payload.get("labels", []):
            raise EventIgnoreError()
        
        return Variables(variables={
            "title": payload["issue"]["title"],
            "author": payload["issue"]["user"]["login"],
            "url": payload["issue"]["html_url"],
            "body": payload["issue"]["body"],
        })
```

## Event YAML

```yaml
identity:
  name: issues_created
  author: your-org
  label:
    en_US: Issue Created
parameters:
  - name: label
    type: string
    required: false
    label:
      en_US: Filter by Label
    form: form
output_schema:
  type: object
  properties:
    title: { type: string }
    author: { type: string }
    url: { type: string }
    body: { type: string }
```

## Subscription Types UI

| Constructor Implementation | UI Option Shown |
|---------------------------|-----------------|
| `_create_subscription` + `_validate_api_key` | "Create with API Key" |
| `_create_subscription` + OAuth methods | "Create with OAuth" |
| Only `_create_subscription` (no auth) | "Paste URL to create subscription" |

## Error Types

| Exception | When to Raise |
|-----------|--------------|
| `TriggerValidationError` | Webhook signature/HMAC validation fails |
| `TriggerDispatchError` | Cannot parse or route the webhook |
| `EventIgnoreError` | Event should be filtered out |
| `SubscriptionError` | API call to create/delete subscription fails |
