from __future__ import annotations

import asyncio
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def canonical_entry_bytes(entry: dict[str, Any]) -> bytes:
    """Serialize entry deterministically excluding the per-entry 'hash' digest."""
    body = {k: v for k, v in entry.items() if k != "hash"}
    return json.dumps(body, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode("utf-8")


def compute_entry_hash(prev_hash: str, entry: dict[str, Any]) -> str:
    h = hashlib.sha256()
    h.update(prev_hash.encode("ascii"))
    h.update(b"\n")
    h.update(canonical_entry_bytes(entry))
    return h.hexdigest()


class AuditLog:
    """Append-only SHA-256 hash-chained JSONL audit writer guarded by an asyncio lock."""

    def __init__(self, path: Path) -> None:
        self.path = path.resolve(strict=False)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = asyncio.Lock()
        self._prev_hash, self._next_seq = self._recover_chain_head()

    def _recover_chain_head(self) -> tuple[str, int]:
        if not self.path.exists():
            return GENESIS_HASH, 0

        prev_hash = GENESIS_HASH
        seq = -1
        with self.path.open("rb") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    break
                if not isinstance(obj, dict):
                    break
                digest = obj.get("hash")
                entry_seq = obj.get("seq")
                if isinstance(digest, str) and len(digest) == 64:
                    prev_hash = digest
                if isinstance(entry_seq, int) and entry_seq >= 0:
                    seq = entry_seq
        return prev_hash, seq + 1

    async def record(self, event: dict[str, Any]) -> str:
        async with self._lock:
            entry: dict[str, Any] = {
                "seq": self._next_seq,
                "ts": datetime.now(timezone.utc).isoformat(),
                "prev_hash": self._prev_hash,
                **event,
            }
            entry_hash = compute_entry_hash(self._prev_hash, entry)
            entry["hash"] = entry_hash

            line = (json.dumps(entry, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                view = memoryview(line)
                written = 0
                while written < len(view):
                    written += os.write(fd, view[written:])
            finally:
                os.close(fd)

            self._prev_hash = entry_hash
            self._next_seq += 1
            return entry_hash
