#!/usr/bin/env python3
"""
Move late imports to the top of a file, deduplicating.
Keeps shebang and module docstring at the very top.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Tuple

IMPORT_LINE = re.compile(r"^\s*(from\s+\S+\s+import|import\s+\S+)")


def find_header_end(lines: List[str]) -> Tuple[int, int]:
    i = 0
    # shebang
    if i < len(lines) and lines[i].startswith("#!"):
        i += 1
    # module docstring ("""...""" or '''...''')
    if i < len(lines) and re.match(r'\s*[ru]?(?P<q>["\']{3})', lines[i], re.I):
        q = re.match(r'\s*[ru]?([\'"]{3})', lines[i], re.I).group(1)
        j = i + 1
        while j < len(lines):
            if q in lines[j]:
                j += 1
                break
            j += 1
        i = j
    # group header imports + blank lines + comments
    k = i
    while k < len(lines) and (
        IMPORT_LINE.match(lines[k])
        or lines[k].strip() == ""
        or lines[k].lstrip().startswith("#")
    ):
        k += 1
    return i, k


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python scripts/move_imports_top.py <file.py>")
        return 2

    path = Path(sys.argv[1])
    text = path.read_text()
    lines = text.splitlines(True)

    start, end = find_header_end(lines)
    header_imports = [ln for ln in lines[start:end] if IMPORT_LINE.match(ln)]
    seen = {ln.strip() for ln in header_imports}

    grabbed: List[str] = []
    remove_idx: List[int] = []
    for idx in range(end, len(lines)):
        ln = lines[idx]
        if IMPORT_LINE.match(ln):
            key = ln.strip()
            if key not in seen:
                grabbed.append(ln)
                seen.add(key)
            remove_idx.append(idx)

    if not grabbed:
        print(f"{path}: aucun import tardif.")
        return 0

    for idx in reversed(remove_idx):
        del lines[idx]

    if end and lines[end - 1].strip() != "":
        grabbed.insert(0, "\n")

    lines[end:end] = grabbed
    path.write_text("".join(lines))
    print(f"{path}: {len(grabbed)} import(s) déplacé(s) en tête.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
