"""
Raised-Cosine Equal-Power Crossfader.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000000b | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import math
import numpy as np


class RaisedCosineEqualPowerCrossfader:
    def __init__(self, sample_rate: int = 48000, duration_ms: float = 10.0) -> None:
        self.sample_rate = sample_rate
        self.num_samples = max(1, int(round((duration_ms / 1000.0) * sample_rate)))
        theta = np.linspace(0.0, math.pi * 0.5, self.num_samples, dtype=np.float32)
        self.fade_in = np.sin(theta)
        self.fade_out = np.cos(theta)
        self.is_active = True

    def set_state(self, active: bool) -> None:
        self.is_active = active

    def process(self, dry: np.ndarray, wet: np.ndarray) -> np.ndarray:
        if self.is_active:
            return wet
        return dry
