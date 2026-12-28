#!/usr/bin/env python3
"""Validate the APLCE registry using only Python's standard library."""
import json, re, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
data=json.loads((root/"registry/languages.json").read_text(encoding="utf-8"))
entries=data.get("entries")
if not isinstance(entries,list) or not entries:
    sys.exit("ERROR: entries must be a non-empty array")
ids=set()
for i,e in enumerate(entries):
    for key in ("id","name","category","extensions","status","notes"):
        if key not in e: sys.exit(f"ERROR: entry {i} missing {key}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",e["id"]): sys.exit(f"ERROR: invalid id {e['id']}")
    if e["id"] in ids: sys.exit(f"ERROR: duplicate id {e['id']}")
    ids.add(e["id"])
    if e["status"] not in {"verified","provisional","project-defined","format"}: sys.exit(f"ERROR: invalid status {e['status']}")
    if not e["extensions"] or any(not isinstance(x,str) or not x for x in e["extensions"]): sys.exit(f"ERROR: invalid extensions for {e['id']}")
print(f"APLCE registry valid: {len(entries)} entries; {len(ids)} unique IDs. Extension collisions are permitted.")
