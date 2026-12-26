"""
Direct Form II Transposed 40Hz Butterworth High-Pass Biquad.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000000d | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import math
import numpy as np


class BiquadButterworthHighPass40Hz:
    def __init__(self) -> None:
        fs = 48000.0
        fc = 40.0
        k = math.tan(math.pi * fc / fs)
        k2 = k * k
        sqrt2 = math.sqrt(2.0)
        norm = 1.0 + sqrt2 * k + k2

        self.b0 = 1.0 / norm
        self.b1 = -2.0 / norm
        self.b2 = 1.0 / norm
        self.a1 = 2.0 * (k2 - 1.0) / norm
        self.a2 = (1.0 - sqrt2 * k + k2) / norm
        self.s1 = 0.0
        self.s2 = 0.0

    def process_frame(self, samples: np.ndarray) -> np.ndarray:
        n = len(samples)
        if n == 0:
            return samples
        filtered = np.empty(n, dtype=np.float32)
        s1, s2 = self.s1, self.s2
        b0, b1, b2 = self.b0, self.b1, self.b2
        a1, a2 = self.a1, self.a2

        for i in range(n):
            x = float(samples[i])
            y = b0 * x + s1
            s1 = b1 * x - a1 * y + s2
            s2 = b2 * x - a2 * y
            filtered[i] = y

        self.s1, self.s2 = s1, s2
        return filtered

    def reset(self) -> None:
        self.s1 = 0.0
        self.s2 = 0.0
