#!/usr/bin/env python3
"""Search the DeFi bug-pattern database. Stdlib-only.

Usage:
    python3 tools/pattern_search.py classes
    python3 tools/pattern_search.py list [--class CLASS]
    python3 tools/pattern_search.py search KEYWORD [KEYWORD...]
    python3 tools/pattern_search.py show ID_OR_SLUG

Patterns live in ../patterns/*.md relative to this file (or ./patterns
when run from the repo root). Each file starts with:

    # Title
    Class: <class>
    Severity: <text>
    Tags: tag1, tag2
"""

import re
import sys
from pathlib import Path


def patterns_dir():
    here = Path(__file__).resolve().parent
    candidates = [here.parent / "patterns", Path.cwd() / "patterns"]
    for c in candidates:
        if c.is_dir():
            return c
    return candidates[0]


def load_patterns():
    pats = []
    for path in sorted(patterns_dir().glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = path.stem
        cls = "unknown"
        severity = ""
        tags = []
        for line in text.splitlines()[:12]:
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("Class:"):
                cls = line.split(":", 1)[1].strip()
            elif line.startswith("Severity:"):
                severity = line.split(":", 1)[1].strip()
            elif line.startswith("Tags:"):
                tags = [t.strip() for t in line.split(":", 1)[1].split(",") if t.strip()]
        m = re.match(r"(\d+)-(.+)", path.stem)
        pid = m.group(1) if m else path.stem
        slug = m.group(2) if m else path.stem
        pats.append(
            {
                "id": pid,
                "slug": slug,
                "title": title,
                "class": cls,
                "severity": severity,
                "tags": tags,
                "path": path,
                "text": text,
            }
        )
    return pats


def cmd_classes(pats):
    counts = {}
    for p in pats:
        counts[p["class"]] = counts.get(p["class"], 0) + 1
    for cls in sorted(counts):
        print(f"{cls} ({counts[cls]})")
    return 0


def cmd_list(pats, args):
    cls_filter = None
    if "--class" in args:
        i = args.index("--class")
        if i + 1 < len(args):
            cls_filter = args[i + 1]
    shown = 0
    for p in pats:
        if cls_filter and p["class"] != cls_filter:
            continue
        print(f"{p['id']}  [{p['class']}]  {p['title']}")
        shown += 1
    if shown == 0:
        print("no patterns matched", file=sys.stderr)
        return 1
    return 0


def cmd_search(pats, args):
    if not args:
        print("usage: search KEYWORD [KEYWORD...]", file=sys.stderr)
        return 2
    query = " ".join(args).lower()
    hits = []
    for p in pats:
        haystack = (p["title"] + " " + p["class"] + " " + " ".join(p["tags"]) + " " + p["text"]).lower()
        if query in haystack:
            hits.append(p)
    for p in hits:
        print(f"{p['id']}  [{p['class']}]  {p['title']}")
    if not hits:
        print("no patterns matched", file=sys.stderr)
        return 1
    return 0


def cmd_show(pats, args):
    if not args:
        print("usage: show ID_OR_SLUG", file=sys.stderr)
        return 2
    key = args[0].lower()
    for p in pats:
        if p["id"] == key or p["id"] == key.zfill(2) or p["slug"] == key or key in p["slug"]:
            print(p["text"])
            return 0
    print(f"pattern not found: {args[0]}", file=sys.stderr)
    return 1


def main(argv):
    pats = load_patterns()
    if not argv:
        print(__doc__.strip())
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "classes":
        return cmd_classes(pats)
    if cmd == "list":
        return cmd_list(pats, args)
    if cmd == "search":
        return cmd_search(pats, args)
    if cmd == "show":
        return cmd_show(pats, args)
    print(f"unknown command: {cmd}", file=sys.stderr)
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
