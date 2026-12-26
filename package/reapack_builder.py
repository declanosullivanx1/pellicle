"""
ReaPack Repository XML Generator.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000018 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import hashlib
from pathlib import Path


def generate_reapack_xml(jsfx_path: Path) -> str:
    digest = hashlib.sha256(jsfx_path.read_bytes()).hexdigest()
    return f"""<?xml version="1.0" encoding="utf-8"?>
<index version="1" name="Pellicle Audio Core">
  <category name="Noise Reduction">
    <reapack name="voice_isolation_buffer.jsfx" type="effect" desc="Pellicle Voice Core">
      <version name="1.0.0" time="2026-12-26T06:09:00Z">
        <source file="voice_isolation_buffer.jsfx" sha256="{digest}">
          https://raw.githubusercontent.com/oxbow-audio/pellicle-voice-core/main/modalities/jsfx/voice_isolation_buffer.jsfx
        </source>
      </version>
    </reapack>
  </category>
</index>
"""
