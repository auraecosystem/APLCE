from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cli_bridge_mcp import GENESIS_HASH, compute_entry_hash


@dataclass(frozen=True)
class VerificationReport:
    ok: bool
    entries_checked: int
    head_hash: str
    error_code: str | None = None
    line_number: int | None = None
    detail: str | None = None


def verify_chain(path: Path) -> VerificationReport:
    if not path.exists():
        return VerificationReport(
            ok=False,
            entries_checked=0,
            head_hash=GENESIS_HASH,
            error_code="E_MISSING_FILE",
            detail=f"Audit log does not exist: {path}",
        )

    expected_prev = GENESIS_HASH
    expected_seq = 0
    checked = 0

    with path.open("rb") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue

            try:
                entry: Any = json.loads(stripped.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_JSON_PARSE",
                    line_number=line_no,
                    detail=str(exc),
                )

            if not isinstance(entry, dict):
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_SCHEMA",
                    line_number=line_no,
                    detail="Entry must be a JSON object",
                )

            seq = entry.get("seq")
            prev_hash = entry.get("prev_hash")
            recorded_hash = entry.get("hash")

            if seq != expected_seq:
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_SEQ_GAP",
                    line_number=line_no,
                    detail=f"Expected seq={expected_seq}, got {seq!r}",
                )

            if prev_hash != expected_prev:
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_PREV_HASH_MISMATCH",
                    line_number=line_no,
                    detail=f"Expected prev_hash={expected_prev}, got {prev_hash!r}",
                )

            if not isinstance(recorded_hash, str):
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_MISSING_HASH",
                    line_number=line_no,
                    detail="Missing string 'hash' field",
                )

            recomputed = compute_entry_hash(expected_prev, entry)
            if recomputed != recorded_hash:
                return VerificationReport(
                    ok=False,
                    entries_checked=checked,
                    head_hash=expected_prev,
                    error_code="E_HASH_MISMATCH",
                    line_number=line_no,
                    detail=f"Computed {recomputed}, recorded {recorded_hash}",
                )

            expected_prev = recorded_hash
            expected_seq += 1
            checked += 1

    return VerificationReport(ok=True, entries_checked=checked, head_hash=expected_prev)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify SHA-256 hash chain in MCP JSONL audit log.")
    parser.add_argument("log_path", type=Path, help="Path to .mcp-audit.jsonl")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")
    args = parser.parse_args(argv)

    report = verify_chain(args.log_path)
    if args.json:
        print(json.dumps(report.__dict__, sort_keys=True))
    elif report.ok:
        print(f"OK entries={report.entries_checked} head={report.head_hash}")
    else:
        print(
            f"FAIL code={report.error_code} line={report.line_number} "
            f"entries={report.entries_checked} detail={report.detail}",
            file=sys.stderr,
        )
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
