# Third-Party Signature Verification

Dify Community Edition supports third-party signature verification, allowing administrators to securely install plugins that are not published on the Dify Marketplace without completely disabling signature checks.

## Use Cases

- Enterprise deployments where administrators review plugins before approval
- Plugin developers who want to distribute signed plugins with public keys
- Organizations that cannot disable signature verification for security reasons

## Generating a Key Pair

```bash
dify signature generate -f your_key_pair
```

This creates two files in the current directory:
- `your_key_pair.private.pem` — keep secret, used to sign plugins
- `your_key_pair.public.pem` — distribute to administrators for verification

## Signing a Plugin

```bash
dify signature sign your_plugin.difypkg -p your_key_pair.private.pem
```

Output: `your_plugin.signed.difypkg`

## Verifying a Signature

```bash
dify signature verify your_plugin.signed.difypkg -p your_key_pair.public.pem
```

## Enforcing Signature Verification in Dify

### 1. Place the Public Key

```bash
mkdir -p docker/volumes/plugin_daemon/public_keys
cp your_key_pair.public.pem docker/volumes/plugin_daemon/public_keys/
```

### 2. Configure Environment Variables

Create or edit `docker-compose.override.yaml`:

```yaml
services:
  plugin_daemon:
    environment:
      FORCE_VERIFYING_SIGNATURE: "true"
      THIRD_PARTY_SIGNATURE_VERIFICATION_ENABLED: "true"
      THIRD_PARTY_SIGNATURE_VERIFICATION_PUBLIC_KEYS: /app/storage/public_keys/your_key_pair.public.pem
```

You can specify multiple public keys separated by commas.

### 3. Restart Dify

```bash
cd docker
docker compose down
docker compose up -d
```

After restart, only plugins signed with the approved private keys can be installed.

## Workflow Summary

| Role | Action |
|------|--------|
| **Developer** | Generates key pair → signs `.difypkg` → distributes signed plugin + public key |
| **Admin** | Receives public key → adds to Dify config → only accepts signed plugins |
