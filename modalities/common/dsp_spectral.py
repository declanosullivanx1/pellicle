"""
Classical Frequency-Domain Spectral Subtraction DSP Baseline.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000000c | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import numpy as np


class SpectralSubtractor:
    def __init__(
        self,
        sample_rate: int = 48000,
        fft_size: int = 512,
        alpha: float = 2.0,
        beta: float = 0.05,
    ) -> None:
        self.sample_rate = sample_rate
        self.fft_size = fft_size
        self.alpha = alpha
        self.beta = beta
        self.num_bins = (fft_size // 2) + 1
        self.noise_psd = np.ones(self.num_bins, dtype=np.float32) * 1e-4
        self.window = np.hanning(fft_size).astype(np.float32)

    def process_block(self, in_samples: np.ndarray) -> np.ndarray:
        n = len(in_samples)
        if n > self.fft_size:
            in_samples = in_samples[:self.fft_size]
        padded = np.zeros(self.fft_size, dtype=np.float32)
        padded[:len(in_samples)] = in_samples

        windowed = padded * self.window
        stft = np.fft.rfft(windowed)
        mag = np.abs(stft)
        phase = np.angle(stft)

        # Power spectral density subtraction
        power = mag ** 2
        clean_power = np.maximum(power - self.alpha * self.noise_psd, self.beta * power)
        clean_mag = np.sqrt(clean_power)

        clean_stft = clean_mag * np.exp(1j * phase)
        recon = np.fft.irfft(clean_stft, n=self.fft_size)
        return (recon[:n] * self.window[:n]).astype(np.float32)
