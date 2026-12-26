"""
GATE-04 Binary Release Gate Evaluator.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000019 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import hashlib
from pathlib import Path


def evaluate_gate_04(root: Path) -> dict:
    web_index = (root / "modalities" / "web" / "index.html").read_text(encoding="utf-8")
    assert "default-src" in web_index, "Missing CSP"
    return {"status": "APPROVED_FOR_RELEASE", "digest": hashlib.sha256(web_index.encode()).hexdigest()}
