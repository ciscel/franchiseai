#!/usr/bin/env python3
"""
Converts this project's legacy plain-text markdown records (first line
"Type: value", followed by "key: value" lines) into genuine OKF v0.1
conformant files: YAML frontmatter block + markdown body.

Files already in real OKF v0.1 format (starting with "---") are left
untouched. index.md files with their own frontmatter are also left alone.

Usage: python3 convert_to_okf_v01.py /path/to/bundle
"""

import sys, re
from pathlib import Path

# Fields that map to OKF's reserved/queryable frontmatter fields directly.
RESERVED_FIELD_MAP = {
    "type": "type",
}


def parse_legacy_file(text):
    """Parse the legacy 'Key: value' line format used throughout this project.
    Multi-line values (indented continuation lines) are folded into the
    previous key's value."""
    lines = text.splitlines()
    fields = {}
    order = []
    current_key = None

    for line in lines:
        m = re.match(r"^(\w+):\s*(.*)", line)
        if m and not line.startswith(" ") and not line.startswith("\t"):
            key, val = m.group(1), m.group(2).strip()
            fields[key] = val
            order.append(key)
            current_key = key
        elif current_key and line.strip():
            # continuation line -- fold into previous field's value
            fields[current_key] = (fields[current_key] + " " + line.strip()).strip()

    return fields, order


def to_yaml_scalar(value):
    """Minimal, safe YAML scalar quoting -- quotes if the value contains
    characters that would otherwise confuse a YAML parser."""
    if re.match(r"^\[.*\]$", value):  # already a list literal, leave as-is
        return value
    needs_quotes = any(c in value for c in [":", "#", "\n"]) or value.strip() != value
    if needs_quotes:
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'
    return value


def convert_file(path):
    text = path.read_text()
    if text.lstrip().startswith("---"):
        return False, "already OKF v0.1 conformant, skipped"

    fields, order = parse_legacy_file(text)
    if "Type" not in fields and "type" not in fields:
        return False, "no Type field found, skipped (likely a non-record file)"

    type_val = fields.get("Type", fields.get("type"))

    # Build frontmatter: type first, then everything else as producer-defined keys
    frontmatter_lines = ["---", f"type: {to_yaml_scalar(type_val)}"]
    body_fields = []
    for key in order:
        if key == "Type":
            continue
        frontmatter_lines.append(f"{key.lower()}: {to_yaml_scalar(fields[key])}")
    frontmatter_lines.append("---")

    # Body: a short human-readable rendering of the same content, since the
    # legacy files had no separate prose body -- this satisfies OKF's
    # "frontmatter + markdown body" structure without losing any content.
    body_lines = [f"# {type_val}", ""]
    for key in order:
        if key == "Type":
            continue
        body_lines.append(f"**{key}**: {fields[key]}")
        body_lines.append("")

    new_content = "\n".join(frontmatter_lines) + "\n\n" + "\n".join(body_lines)
    path.write_text(new_content)
    return True, "converted"


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 convert_to_okf_v01.py /path/to/bundle")
        sys.exit(1)

    root = Path(sys.argv[1])
    converted, skipped = 0, 0
    for path in root.rglob("*.md"):
        ok, reason = convert_file(path)
        if ok:
            converted += 1
            print(f"  converted: {path.relative_to(root)}")
        else:
            skipped += 1
    print(f"\n{converted} converted, {skipped} skipped, in {root}")


if __name__ == "__main__":
    main()
