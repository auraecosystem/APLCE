#!/usr/bin/env python3
"""Structural validator for APLCE Scheme-like conformance specifications.

Checks source integrity and test inventory only. It does not execute LMLM,
Scheme forms, mathematical operations, or cryptographic primitives.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def check_delimiters(source: str) -> None:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[tuple[str, int, int]] = []
    line = 1
    column = 0
    in_string = False
    escaped = False
    in_comment = False

    for char in source:
        column += 1
        if char == "\n":
            line += 1
            column = 0
            in_comment = False
            continue
        if in_comment:
            continue
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == ";":
            in_comment = True
        elif char == '"':
            in_string = True
        elif char in "([{":
            stack.append((char, line, column))
        elif char in ")]}":
            if not stack or stack[-1][0] != pairs[char]:
                raise ValueError(f"unmatched {char!r} at {line}:{column}")
            stack.pop()

    if in_string:
        raise ValueError("unterminated string literal")
    if stack:
        char, start_line, start_column = stack[-1]
        raise ValueError(
            f"unclosed {char!r} opened at {start_line}:{start_column}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--suite", default="conformance/math_v4.scm",
        help="path to the conformance suite",
    )
    args = parser.parse_args()
    path = Path(args.suite)
    if not path.is_file():
        print(f"ERROR: suite not found: {path}", file=sys.stderr)
        return 1

    source = path.read_text(encoding="utf-8")
    try:
        check_delimiters(source)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not re.search(r'^\(version\s+"\d+\.\d+\.\d+"\)\s*$', source, re.M):
        print("ERROR: missing semantic-version metadata", file=sys.stderr)
        return 1
    if not re.search(r'^\(suite\s+"[^"]+"\)\s*$', source, re.M):
        print("ERROR: missing suite metadata", file=sys.stderr)
        return 1

    groups = re.findall(r'^\(test\s+"([^"]+)"\s*$', source, re.M)
    cases = re.findall(r'^\s+\("([^"]+)"\s*$', source, re.M)
    if not groups:
        print("ERROR: no test groups found", file=sys.stderr)
        return 1
    if not cases:
        print("ERROR: no named test cases found", file=sys.stderr)
        return 1
    if len(groups) != len(set(groups)):
        print("ERROR: duplicate test-group names", file=sys.stderr)
        return 1

    if path.name == "complexity_theory_v1.scm":
        required = (
            "TRUE", "FALSE", "UNKNOWN", "class-subset?", "class-equal?",
            "class-separate?", "verify-sat", "logic-and", "logic-or",
        )
        missing = [item for item in required if item not in source]
        if missing:
            print("ERROR: complexity suite missing required contract(s): "
                  + ", ".join(missing), file=sys.stderr)
            return 1

    for marker in ("TODO: fill", "REPLACE_ME"):
        if marker in source:
            print(f"ERROR: unresolved placeholder {marker!r}", file=sys.stderr)
            return 1

    print(
        f"STRUCTURE OK — {path}: {len(groups)} groups, {len(cases)} named cases. "
        "Runtime semantics were not executed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
