# Persistent Storage (KV) Reference

Plugins run statelessly by default — each request is independent. For multi-turn state, conversation history, caching, or file persistence, use the built-in KV storage system.

## Why Use Storage?

Without storage, every tool call starts fresh. You cannot:
- Remember user preferences across invocations
- Maintain conversation context
- Cache expensive API results
- Store uploaded files between requests

The KV storage solves this by providing a simple key-value database scoped to each plugin installation.

## Accessing Storage

```python
storage = self.session.storage
```

This object is available inside any plugin class (Tool, Endpoint, AgentStrategy, etc.).

## API Methods

### `set(key: str, val: bytes) -> None`

Store data. The value must be `bytes`.

```python
# Store a string
storage.set("user_name", "Alice".encode('utf-8'))

# Store JSON
import json
prefs = {"theme": "dark", "language": "zh"}
storage.set("user_prefs", json.dumps(prefs).encode('utf-8'))

# Store binary file data
with open("uploaded.pdf", "rb") as f:
    storage.set("last_upload", f.read())
```

### `get(key: str) -> bytes | None`

Retrieve data. Returns `None` if the key does not exist.

```python
# Retrieve string
raw = storage.get("user_name")
if raw:
    name = raw.decode('utf-8')
    print(f"Hello, {name}")

# Retrieve JSON
raw = storage.get("user_prefs")
if raw:
    prefs = json.loads(raw.decode('utf-8'))
    theme = prefs.get("theme", "light")

# Retrieve binary
pdf_bytes = storage.get("last_upload")
if pdf_bytes:
    with open("restored.pdf", "wb") as f:
        f.write(pdf_bytes)
```

### `delete(key: str) -> None`

Remove a key permanently.

```python
storage.delete("temporary_cache")
```

## Storage Scope & Limits

| Aspect | Behavior |
|--------|----------|
| **Scope** | Per-plugin installation (each workspace installation gets isolated storage) |
| **Key type** | `str` |
| **Value type** | `bytes` only |
| **Size limit** | Declared in `manifest.yaml` under `resource.permission.storage.size` (bytes) |
| **Persistence** | Survives plugin restarts and updates |

## Best Practices

### 1. Always Encode/Decode Explicitly

```python
# Good
storage.set("key", "value".encode('utf-8'))
value = storage.get("key").decode('utf-8')

# Bad — will raise TypeError
storage.set("key", "value")  # string is not bytes
```

### 2. Handle Missing Keys Gracefully

```python
data = storage.get("maybe_missing")
if data is None:
    # Initialize default
    data = b'{}'
```

### 3. Use Namespaced Keys

Prevent collisions between different features in the same plugin:

```python
storage.set(f"user:{user_id}:prefs", ...)
storage.set(f"session:{session_id}:history", ...)
storage.set(f"cache:weather:{city}", ...)
```

### 4. Serialize Complex Data

```python
import json
import pickle  # NOT recommended — use JSON for safety

# Good: JSON for dicts/lists
storage.set("config", json.dumps({"timeout": 30, "retries": 3}).encode('utf-8'))

# Avoid: pickle is unsafe and may not work across plugin updates
```

### 5. Cache with Expiration (Manual)

The KV store has no built-in TTL. Implement expiration manually:

```python
import time
import json

def cache_set(key: str, value: dict, ttl_seconds: int):
    payload = {
        "expires_at": time.time() + ttl_seconds,
        "data": value,
    }
    storage.set(key, json.dumps(payload).encode('utf-8'))

def cache_get(key: str) -> dict | None:
    raw = storage.get(key)
    if not raw:
        return None
    payload = json.loads(raw.decode('utf-8'))
    if payload["expires_at"] < time.time():
        storage.delete(key)
        return None
    return payload["data"]
```

## Common Use Cases

| Use Case | Pattern |
|----------|---------|
| **User preferences** | `storage.set("prefs", json.dumps(prefs).encode())` |
| **Conversation history** | Append messages, store as JSON list |
| **API token cache** | Store OAuth tokens with manual TTL |
| **Rate limit tracking** | Store request timestamps |
| **File upload buffer** | Store raw bytes, retrieve later |
| **Intermediate results** | Cache expensive computation results |

## Storage Permission

You must declare storage usage in `manifest.yaml`:

```yaml
resource:
  permission:
    storage:
      enabled: true
      size: 1048576  # 1 MB in bytes
```

Without this, `self.session.storage` will not be available.
