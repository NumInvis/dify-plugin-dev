#!/usr/bin/env python3
"""
Dify Plugin Manifest Validator
Usage: python manifest_validator.py <path/to/manifest.yaml>
Checks manifest.yaml for common errors that cause packaging failures.
"""

import sys
import os
import yaml

REQUIRED_TOP_LEVEL = ["version", "type", "author", "name", "label", "created_at", "icon", "resource", "plugins", "meta"]
REQUIRED_META = ["version", "arch", "runner"]
REQUIRED_RUNNER = ["language", "version", "entrypoint"]
VALID_TYPES = ["plugin"]
VALID_ARCH = ["amd64", "arm64"]
VALID_LANGUAGES = ["python"]


def fail(msg: str):
    print(f"[FAIL] {msg}")
    return False


def ok(msg: str):
    print(f"[OK]   {msg}")
    return True


def warn(msg: str):
    print(f"[WARN] {msg}")


def validate_manifest(path: str) -> bool:
    if not os.path.isfile(path):
        print(f"File not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            print(f"Invalid YAML: {e}")
            return False

    if not isinstance(data, dict):
        print("Manifest root must be a mapping")
        return False

    all_ok = True
    base_dir = os.path.dirname(os.path.abspath(path))

    # Top-level fields
    for field in REQUIRED_TOP_LEVEL:
        if field not in data:
            all_ok &= fail(f"Missing required top-level field: '{field}'")
        else:
            all_ok &= ok(f"Top-level field '{field}' present")

    # Type
    if data.get("type") not in VALID_TYPES:
        all_ok &= fail(f"Invalid type '{data.get('type')}'. Must be one of: {VALID_TYPES}")

    # Name
    name = data.get("name", "")
    if not name or not name.replace("-", "").replace("_", "").isalnum():
        all_ok &= fail(f"Invalid name '{name}'. Use lowercase letters, numbers, hyphens, underscores only.")

    # Label i18n
    label = data.get("label", {})
    if "en_US" not in label:
        all_ok &= fail("label.en_US is required")
    else:
        all_ok &= ok("label.en_US present")

    # Icon exists
    icon = data.get("icon", "")
    icon_path = os.path.join(base_dir, "_assets", icon) if not os.path.isabs(icon) else os.path.join(base_dir, icon)
    if not os.path.isfile(icon_path):
        warn(f"Icon file not found at expected path: {icon_path}")
    else:
        ok(f"Icon file found: {icon}")

    # Resource.permission
    resource = data.get("resource", {})
    perm = resource.get("permission", {})
    if not perm:
        warn("No permissions declared. Plugin may be non-functional.")
    else:
        ok(f"Permissions declared: {list(perm.keys())}")

    # Meta
    meta = data.get("meta", {})
    for field in REQUIRED_META:
        if field not in meta:
            all_ok &= fail(f"Missing meta.{field}")
        else:
            all_ok &= ok(f"meta.{field} present")

    # Arch
    arch = meta.get("arch", [])
    for a in arch:
        if a not in VALID_ARCH:
            all_ok &= fail(f"Invalid architecture: '{a}'")

    # Runner
    runner = meta.get("runner", {})
    for field in REQUIRED_RUNNER:
        if field not in runner:
            all_ok &= fail(f"Missing meta.runner.{field}")
    if runner.get("language") not in VALID_LANGUAGES:
        all_ok &= fail(f"Unsupported language: '{runner.get('language')}'")
    if runner.get("version") != "3.12":
        warn(f"Runner version is '{runner.get('version')}', recommended: '3.12'")

    # Plugins section paths exist
    plugins = data.get("plugins", {})
    for ptype, files in plugins.items():
        if not isinstance(files, list):
            all_ok &= fail(f"plugins.{ptype} must be a list")
            continue
        for fpath in files:
            full = os.path.join(base_dir, fpath)
            if not os.path.isfile(full):
                all_ok &= fail(f"Plugin file not found: {fpath} (looked at {full})")
            else:
                ok(f"Plugin file exists: {fpath}")

    # Privacy
    privacy = data.get("privacy", "")
    if not privacy:
        warn("privacy field is empty. Required for Marketplace publishing.")
    elif privacy.startswith("http"):
        ok("Privacy policy is a URL")
    else:
        privacy_path = os.path.join(base_dir, privacy)
        if not os.path.isfile(privacy_path):
            warn(f"Privacy file not found: {privacy}")
        else:
            ok("Privacy file found")

    # README
    readme_path = os.path.join(base_dir, "README.md")
    if not os.path.isfile(readme_path):
        all_ok &= fail("README.md is required but not found")
    else:
        ok("README.md found")

    print("\n" + ("✅ Manifest validation PASSED" if all_ok else "❌ Manifest validation FAILED"))
    return all_ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python manifest_validator.py <path/to/manifest.yaml>")
        sys.exit(1)
    success = validate_manifest(sys.argv[1])
    sys.exit(0 if success else 1)
