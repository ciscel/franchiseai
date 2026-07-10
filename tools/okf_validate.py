#!/usr/bin/env python3
"""
OKF v0.1 Validator — validates real YAML-frontmatter conformant bundles.

Checks performed:
  1. Every non-reserved markdown file has parseable YAML frontmatter with
     a non-empty `type` field (per OKF v0.1 conformance criteria, §9).
  2. schedule/dependencies.md (a deliberate multi-record exception to the
     one-record-per-file rule) is parsed as a graph: every depends_on
     reference must resolve to a real task_id, and the graph must be
     acyclic.

Usage: python3 okf_validate.py /path/to/bundle
"""

import sys, re, yaml
from pathlib import Path

RESERVED_FILENAMES = {"index.md", "log.md"}
MULTIRECORD_EXCEPTION_FILENAMES = {"dependencies.md"}  # documented one-off exception to one-record-per-file


def parse_frontmatter(path):
    text = path.read_text()
    if not text.lstrip().startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    try:
        fm = yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        return {"__parse_error__": str(e)}, parts[2] if len(parts) > 2 else ""
    return fm or {}, parts[2]


def find_markdown_files(root):
    return [p for p in root.rglob("*.md") if p.name not in RESERVED_FILENAMES and p.name not in MULTIRECORD_EXCEPTION_FILENAMES]


def validate_frontmatter_conformance(files):
    errors = []
    for path in files:
        fm, _ = parse_frontmatter(path)
        if fm is None:
            errors.append(f"[{path}] No YAML frontmatter block found (missing '---' delimiters).")
            continue
        if "__parse_error__" in fm:
            errors.append(f"[{path}] Frontmatter is not valid YAML: {fm['__parse_error__']}")
            continue
        if "type" not in fm or not fm["type"]:
            errors.append(f"[{path}] Missing or empty required 'type' field in frontmatter.")
    return errors


def parse_dependency_graph_multirecord(dep_file):
    text = dep_file.read_text()
    blocks = re.split(r"\n\s*\n", text)
    graph = {}
    for block in blocks:
        idm = re.search(r"task_id:\s*([\w-]+)", block)
        if not idm:
            continue
        task_id = idm.group(1)
        depm = re.search(r"depends_on:\s*\[([^\]]*)\]", block)
        depends = [d.strip() for d in depm.group(1).split(",") if d.strip()] if depm else []
        graph[task_id] = {"depends_on": depends}
    return graph


def validate_graph(graph):
    errors = []
    for task_id, info in graph.items():
        for dep in info["depends_on"]:
            if dep not in graph:
                errors.append(f"[dependencies.md] Task '{task_id}' depends_on '{dep}', not defined anywhere (dangling reference).")

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {t: WHITE for t in graph}

    def visit(node, path):
        color[node] = GRAY
        for dep in graph.get(node, {}).get("depends_on", []):
            if dep not in graph:
                continue
            if color.get(dep) == GRAY:
                errors.append(f"[dependencies.md] Cycle detected: {' -> '.join(path + [node, dep])}")
            elif color.get(dep) == WHITE:
                visit(dep, path + [node])
        color[node] = BLACK

    for t in graph:
        if color[t] == WHITE:
            visit(t, [])
    return errors


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 okf_validate.py /path/to/bundle")
        sys.exit(1)
    root = Path(sys.argv[1])

    files = find_markdown_files(root)
    frontmatter_errors = validate_frontmatter_conformance(files)

    dep_file = root / "schedule" / "dependencies.md"
    graph_errors = []
    graph_nodes = 0
    if dep_file.exists():
        graph = parse_dependency_graph_multirecord(dep_file)
        graph_nodes = len(graph)
        graph_errors = validate_graph(graph)

    all_errors = frontmatter_errors + graph_errors

    print(f"OKF v0.1 Validation Report — {root}")
    print(f"Files checked: {len(files)} | Dependency graph nodes: {graph_nodes}")
    print("-" * 70)
    if not all_errors:
        print("No errors. All files have valid, conformant frontmatter; dependency graph (if present) has no dangling references or cycles.")
    else:
        print(f"{len(all_errors)} issue(s):\n")
        for e in all_errors:
            print(f"  - {e}")
    print("-" * 70)
    sys.exit(1 if all_errors else 0)


if __name__ == "__main__":
    main()
