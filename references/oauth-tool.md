# OAuth for Tool Plugins

OAuth allows tool plugins to access user data from third-party services (Gmail, GitHub, Notion, etc.) with explicit user consent, without requiring users to manually paste API keys.

## Two-Flow Architecture

1. **Client Setup (Admin/Developer flow)** — Register Dify as an OAuth app on the third-party service; obtain `client_id` and `client_secret`
2. **User Authorization (End-user flow)** — User clicks "Authorize" in Dify; Dify handles token exchange and refresh automatically

## Version Requirements

- Plugin SDK: `dify_plugin>=0.4.2,<0.5.0`
- Dify platform: `minimum_dify_version: "1.7.1"`

Add to `manifest.yaml`:
```yaml
meta:
  minimum_dify_version: "1.7.1"
```

## Provider YAML — OAuth Schema

```yaml
identity:
  author: your-org
  name: gmail
  label:
    en_US: Gmail
  icon: icon.svg

oauth_schema:
  client_schema:
    - name: client_id
      type: secret-input
      required: true
      url: https://developers.google.com/identity/protocols/oauth2
    - name: client_secret
      type: secret-input
      required: true
  credentials_schema:
    - name: access_token
      type: secret-input
    - name: refresh_token
      type: secret-input
    - name: expires_at
      type: secret-input

tools:
  - tools/send_email.yaml
```

## Provider Code

```python
from typing import Any, Mapping
from dify_plugin import ToolProvider
from dify_plugin.entities.oauth import ToolOAuthCredentials
from dify_plugin.errors.tool import ToolProviderCredentialValidationError, ToolProviderOAuthError

class GmailProvider(ToolProvider):
    def _validate_credentials(self, credentials: Mapping[str, Any]) -> None:
        """Validate API-key mode credentials if applicable."""
        pass

    def _oauth_get_authorization_url(
        self, redirect_uri: str, system_credentials: Mapping[str, Any]
    ) -> str:
        """Generate the OAuth authorization URL."""
        client_id = system_credentials["client_id"]
        # Build Google OAuth URL
        url = (
            f"https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={client_id}"
            f"&redirect_uri={redirect_uri}"
            f"&response_type=code"
            f"&scope=https://www.googleapis.com/auth/gmail.send"
            f"&access_type=offline"
            f"&prompt=consent"
        )
        return url

    def _oauth_get_credentials(
        self, redirect_uri: str,
        system_credentials: Mapping[str, Any],
        request: Any,
    ) -> ToolOAuthCredentials:
        """Exchange authorization code for access token."""
        code = request.args.get("code")
        client_id = system_credentials["client_id"]
        client_secret = system_credentials["client_secret"]

        try:
            response = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            response.raise_for_status()
            data = response.json()

            return ToolOAuthCredentials(
                access_token=data["access_token"],
                refresh_token=data.get("refresh_token", ""),
                expires_at=int(time.time()) + data.get("expires_in", 3600),
            )
        except Exception as e:
            raise ToolProviderOAuthError(str(e))

    def _oauth_refresh_credentials(
        self, redirect_uri: str,
        system_credentials: Mapping[str, Any],
        credentials: Mapping[str, Any],
    ) -> ToolOAuthCredentials:
        """Refresh expired access token."""
        refresh_token = credentials["refresh_token"]
        client_id = system_credentials["client_id"]
        client_secret = system_credentials["client_secret"]

        try:
            response = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "refresh_token": refresh_token,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "grant_type": "refresh_token",
                },
            )
            response.raise_for_status()
            data = response.json()

            return ToolOAuthCredentials(
                access_token=data["access_token"],
                refresh_token=refresh_token,
                expires_at=int(time.time()) + data.get("expires_in", 3600),
            )
        except Exception as e:
            raise ToolProviderOAuthError(str(e))
```

## Accessing OAuth Tokens in Tools

```python
from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class SendEmailTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        # Check auth type
        if self.runtime.credential_type == "oauth2":
            access_token = self.runtime.credentials["access_token"]
        else:
            # Fallback to API key mode
            access_token = self.runtime.credentials["api_key"]

        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.post(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            headers=headers,
            json={"raw": "...base64 encoded email..."},
        )
        response.raise_for_status()

        yield self.create_text_message("Email sent successfully")
```

## Key Points

- `self.runtime.credential_type` tells you whether the user authorized via OAuth (`"oauth2"`) or API key (`"api_key"`)
- Dify automatically handles token refresh before calling your tool if `expires_at` has passed
- Store `refresh_token` securely — it is your long-term key to the user's account
- Always implement both `_oauth_get_credentials` and `_oauth_refresh_credentials`
