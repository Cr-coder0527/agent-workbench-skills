#!/usr/bin/env python3
"""Validate this repository's simple scalar-only skill metadata and links."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
folders = sorted((ROOT / "skills").iterdir())
for folder in folders:
    if not folder.is_dir():
        continue
    path = folder / "SKILL.md"
    if not path.is_file():
        errors.append(f"{folder.name}: missing SKILL.md")
        continue
    content = path.read_text(encoding="utf-8")
    parts = content.split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        errors.append(f"{folder.name}: invalid frontmatter delimiters")
        continue
    metadata = {}
    for line in parts[1].splitlines():
        key, sep, value = line.partition(":")
        if not sep or key in metadata or not value.strip():
            errors.append(f"{folder.name}: invalid scalar metadata")
        metadata[key] = value.strip()
    name = metadata.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != folder.name:
        errors.append(f"{folder.name}: invalid or unmatched skill name")
    if not 1 <= len(metadata.get("description", "")) <= 1024:
        errors.append(f"{folder.name}: invalid description")
    if "compatibility" in metadata and len(metadata["compatibility"]) > 500:
        errors.append(f"{folder.name}: compatibility too long")
    if len(content.splitlines()) > 500:
        errors.append(f"{folder.name}: SKILL.md exceeds recommended size")
    for ref in re.findall(r"\]\(([^)]+)\)", parts[2]):
        if "://" not in ref and not ref.startswith("#") and not (folder / ref).is_file():
            errors.append(f"{folder.name}: missing relative resource {ref}")
    print(f"Checked {folder.name}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print("All skill metadata and local links valid.")
