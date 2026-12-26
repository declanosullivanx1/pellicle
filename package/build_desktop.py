"""
Desktop Packaging Generator & AST Anti-Tkinter Auditor.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000017 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import ast
from pathlib import Path


class AstTkinterAuditor:
    FORBIDDEN = {"tkinter", "Tkinter", "_tkinter", "customtkinter"}

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def audit(self):
        verified = []
        for p in self.root.rglob("*.py"):
            if ".venv" in p.parts:
                continue
            tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in self.FORBIDDEN:
                            raise RuntimeError(f"Forbidden Tkinter in {p}")
                elif isinstance(node, ast.ImportFrom):
                    if node.module in self.FORBIDDEN:
                        raise RuntimeError(f"Forbidden Tkinter in {p}")
            verified.append(p)
        return verified
