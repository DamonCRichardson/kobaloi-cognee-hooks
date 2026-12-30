#!/usr/bin/env python3
"""Check this Agent Plugins plugin before committing.

1. plugin.json must validate against the official Agent Plugins 1.1.0 manifest
   schema (vendored verbatim at schemas/plugin-1.1.0.schema.json, Apache-2.0).
   Per the schema's $comment and spec §5.2, unrecognized top-level fields are
   reported and ignored before the remaining manifest is validated.
2. Every skill's SKILL.md frontmatter must satisfy the Agent Skills
   specification (https://agentskills.io/specification), which the Agent
   Plugins spec defers to for the skill format (§7.1).

Usage: python3 scripts/validate.py
Exit status 0 means the checks passed.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "plugin-1.1.0.schema.json"
MANIFEST_PATH = ROOT / "plugin.json"
SKILLS_DIR = ROOT / "skills"

# Allowed top-level manifest fields, from the 1.1.0 schema (spec §5.2).
ALLOWED_FIELDS = {
    "$schema",
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "privacyPolicyUrl",
    "termsOfServiceUrl",
    "keywords",
    "extensions",
}

# Agent Skills name rules: 1-64 chars, lowercase letters, digits, single
# hyphens; must not start or end with a hyphen; must match the folder name.
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

errors: list[str] = []
warnings: list[str] = []


def check_manifest() -> None:
    if not MANIFEST_PATH.is_file():
        errors.append(f"{MANIFEST_PATH.name}: manifest is missing.")
        return
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        errors.append(f"plugin.json is not valid JSON: {e}")
        return
    if not isinstance(manifest, dict):
        errors.append("plugin.json must contain a top-level JSON object.")
        return

    # Report and ignore unrecognized top-level fields, then validate the rest
    # (schema $comment; spec §5.2).
    for key in sorted(set(manifest) - ALLOWED_FIELDS):
        warnings.append(f'plugin.json: ignored unrecognized top-level field "{key}".')
    cleaned = {k: v for k, v in manifest.items() if k in ALLOWED_FIELDS}

    with SCHEMA_PATH.open(encoding="utf-8") as f:
        schema = json.load(f)
    validator = Draft202012Validator(schema)
    for issue in sorted(validator.iter_errors(cleaned), key=lambda i: list(i.absolute_path)):
        path = "/".join(str(p) for p in issue.absolute_path) or "(root)"
        errors.append(f"plugin.json {path}: {issue.message}")


def check_frontmatter(skill_dir: Path, skill_file: Path) -> None:
    text = skill_file.read_text(encoding="utf-8")
    rel = skill_file.relative_to(ROOT)

    # Frontmatter is a YAML block delimited by --- lines at the top of the file.
    if not text.startswith("---"):
        errors.append(f"{rel}: missing YAML frontmatter (file must start with ---).")
        return
    lines = text.splitlines()
    closing = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            closing = i
            break
    if closing is None:
        errors.append(f"{rel}: frontmatter is not closed by a second --- line.")
        return
    try:
        front = yaml.safe_load("\n".join(lines[1:closing]))
    except yaml.YAMLError as e:
        errors.append(f"{rel}: frontmatter is not valid YAML: {e}")
        return
    if not isinstance(front, dict):
        errors.append(f"{rel}: frontmatter must be a YAML mapping.")
        return

    known = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    for key in sorted(set(front) - known):
        warnings.append(f"{rel}: unrecognized frontmatter field \"{key}\".")

    # name: required, Agent Skills naming rules, must match the folder name.
    name = front.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"{rel}: frontmatter field \"name\" is required and must be a non-empty string.")
    else:
        if not (1 <= len(name) <= 64):
            errors.append(f"{rel}: \"name\" must be 1-64 characters (got {len(name)}).")
        if not SKILL_NAME_RE.match(name):
            errors.append(
                f"{rel}: \"name\" must use lowercase letters, digits, and single hyphens "
                f"and must not start or end with a hyphen (got \"{name}\")."
            )
        if name != skill_dir.name:
            errors.append(f"{rel}: \"name\" must match the parent directory name \"{skill_dir.name}\".")

    # description: required, 1-1024 characters, non-empty.
    description = front.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{rel}: frontmatter field \"description\" is required and must be a non-empty string.")
    elif len(description) > 1024:
        errors.append(f"{rel}: \"description\" must be at most 1024 characters (got {len(description)}).")

    # Optional fields: type-check only.
    for field in ("license", "allowed-tools"):
        value = front.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(f"{rel}: \"{field}\" must be a string when present.")
    compatibility = front.get("compatibility")
    if compatibility is not None:
        if not isinstance(compatibility, str):
            errors.append(f"{rel}: \"compatibility\" must be a string when present.")
        elif len(compatibility) > 500:
            errors.append(f"{rel}: \"compatibility\" must be at most 500 characters (got {len(compatibility)}).")
    metadata = front.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()
        ):
            errors.append(f"{rel}: \"metadata\" must be a map from string keys to string values.")


def check_skills() -> None:
    if not SKILLS_DIR.is_dir():
        errors.append("skills/: directory is missing (a plugin may have no skills, but this one must).")
        return
    found = False
    for child in sorted(SKILLS_DIR.iterdir()):
        if not child.is_dir():
            continue
        skill_file = child / "SKILL.md"
        if not skill_file.is_file():
            warnings.append(f"skills/{child.name}/: no SKILL.md, not treated as a skill.")
            continue
        found = True
        check_frontmatter(child, skill_file)
    if not found:
        errors.append("skills/: no skill directory with a SKILL.md was found.")


def main() -> int:
    check_manifest()
    check_skills()
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s).")
        return 1
    print("OK: plugin.json validates against the Agent Plugins 1.1.0 schema;")
    print("OK: skill frontmatter satisfies the Agent Skills specification.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
