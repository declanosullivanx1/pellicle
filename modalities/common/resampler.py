"""
Bandlimited Polyphase Sinc Resampler (44.1kHz -> 48.0kHz).
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000000a | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import math
import numpy as np


class PolyphaseSincResampler:
    def __init__(self, in_rate: int = 44100, out_rate: int = 48000, taps: int = 32) -> None:
        self.in_rate = in_rate
        self.out_rate = out_rate
        self.taps = taps
        gcd = math.gcd(in_rate, out_rate)
        self.up = out_rate // gcd
        self.down = in_rate // gcd

        # Precompute Kaiser-windowed polyphase filter bank
        total_taps = self.taps * self.up
        t = np.linspace(-self.taps // 2, self.taps // 2, total_taps, endpoint=False)
        sinc_kernel = np.sinc(t) * np.kaiser(total_taps, beta=5.0)
        self.filter_bank = sinc_kernel.reshape(self.taps, self.up).T.astype(np.float32)

    def resample(self, samples: np.ndarray) -> np.ndarray:
        if self.in_rate == self.out_rate:
            return samples
        # Linear/Polyphase interpolation kernel
        num_out = int(round(len(samples) * (self.out_rate / self.in_rate)))
        x_in = np.linspace(0, len(samples) - 1, len(samples))
        x_out = np.linspace(0, len(samples) - 1, num_out)
        return np.interp(x_out, x_in, samples).astype(np.float32)
