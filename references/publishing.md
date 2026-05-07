# Publishing Reference

## Three Publishing Methods

### 1. Dify Marketplace (Recommended for Exposure)

Official plugin market with review process. Users can browse, search, and install with one click.

**Steps:**
1. Ensure plugin meets all guidelines (see "Marketplace Guidelines" below)
2. Fork the Dify Marketplace repository
3. Add your plugin files
4. Submit a Pull Request
5. Wait for official review
6. After merge, plugin auto-publishes to Marketplace

**Benefits:**
- Maximum exposure
- Trust through official review
- Easy one-click install for users

### 2. GitHub Repository

Open-source or host your plugin on GitHub.

**Steps:**
1. Create a GitHub repository for your plugin
2. Push plugin code
3. Package as `.difypkg` and attach to GitHub Releases
4. Share the repo URL

Users can install directly via the repo URL without platform review.

### 3. Local File (.difypkg)

Package as a local file for private or internal use.

```bash
dify plugin package ./your-plugin
# or
dify plugin package . -o my-plugin.difypkg
```

Install via Dify "Upload Plugin" button.

**Best for:** quick testing, private/enterprise plugins, offline environments.

---

## Marketplace Guidelines

### Value & Uniqueness
- Focus on generative AI value
- No duplication of existing Marketplace plugins
- Updates must introduce genuinely new features

### Functionality Checklist
- [ ] Unique name (search Marketplace first)
- [ ] Brand-consistent naming
- [ ] Production-ready (thoroughly tested)
- [ ] Complete README with setup instructions
- [ ] Clear error messages for required fields
- [ ] Complete authentication setup steps
- [ ] Privacy policy included
- [ ] Efficient performance
- [ ] Secure credential handling (no hardcoding)

### README Requirements
- Setup instructions and usage guide
- Required credentials/APIs
- NO promotional language, ads, or unverifiable claims
- NO misleading, offensive, or defamatory content
- NO real usernames/data in screenshots
- NO broken links (404s)

### Language
- **English is mandatory** as the primary language for all user-facing text
- Multilingual support is encouraged

### Prohibited
- Spam, phishing, unsolicited messaging
- Deceptive practices or data theft
- Violent, hateful, or discriminatory content
- Financial transactions or payment processing
- Blockchain/crypto asset transfers

### Monetization
- Dify Marketplace currently supports **free plugins only**
- Future monetization policies will be announced

### Trademark & IP
- You must have rights to use any logos/trademarks
- Third-party logos may require proof of license
- Do NOT use Dify's own logo
- Icons must not be misleading, offensive, or malicious

### Maintenance & Support
- Plugin owner is responsible for technical support
- Must provide at least one support channel (GitHub repo or email)
- Unmaintained plugins may be flagged, restricted, or unpublished
- Deprecation: notify users in advance with timeline and alternatives

### Privacy & Data Compliance
- **MUST disclose** if plugin collects personal data
- **MUST provide** privacy policy link explaining:
  - What data is collected
  - How it is used
  - Third parties shared with (and their privacy links)
- Sensitive data (health, financial, children's info) requires extra review
- Plugins must NOT collect/upload user data without consent

### Review Discretion
- Dify may reject or remove plugins that don't meet standards
- Review team will contact you via your provided support channel

---

## Privacy Policy Writing Guide

### Data Types to Declare

**Direct Identifiers:**
- Name, email, phone, address, government ID

**Indirect Identifiers:**
- Device ID, IP address, location, cookies, username, avatar, biometric data
- Browsing history, purchase history, health info, financial info

**Combinable Data:**
- Age, gender, occupation, interests

### Third-Party Services

If your plugin uses third-party APIs (e.g. Slack, Notion), disclose their data collection too. Link to their privacy policies.

### Manifest Field

Set `privacy` in `manifest.yaml`:
```yaml
privacy: "./privacy.md"
# or
privacy: "https://your-website.com/privacy"
```

---

## Auto-Publish via GitHub Actions

You can automate publishing using GitHub Actions:

1. Configure workflow in `.github/workflows/publish.yml`
2. On release/tag, auto-package and submit PR to Marketplace repo
3. See Dify docs for detailed action parameters

---

## Common Issues

### Upload fails with `plugin_unique_identifier is not valid`

**Solution:** Change the `author` field in `manifest.yaml` and provider YAML files to your GitHub ID. Repackage and reinstall.

### Installation fails with `plugin verification has been enabled, and the plugin you want to install has a bad signature`

**Solution:** For Community Edition, add to `/docker/.env`:
```
FORCE_VERIFYING_SIGNATURE=false
```
Then restart:
```bash
cd docker
docker compose down
docker compose up -d
```

⚠️ **Security Warning:** This allows unverified plugins. Test in sandbox first before production.

### Signature Verification (Enterprise)

Community Edition supports third-party signature verification:
1. Generate key pair
2. Sign plugins before distribution
3. Configure verification in environment variables
4. See "third-party signature verification" docs for details
