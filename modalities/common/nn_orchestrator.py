"""
Hybrid Real-Time Voice Isolation Orchestrator.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000000e | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import time
from typing import Optional, Tuple
import numpy as np
from modalities.common.dsp_spectral import SpectralSubtractor
from modalities.common.crossfade import RaisedCosineEqualPowerCrossfader
from modalities.common.rumble_filter import BiquadButterworthHighPass40Hz


class HybridVoiceIsolationOrchestrator:
    def __init__(
        self,
        onnx_model_path: Optional[str] = None,
        sample_rate: int = 48000,
        frame_size: int = 512,
        hop_size: int = 128,
    ) -> None:
        self.sample_rate = sample_rate
        self.frame_size = frame_size
        self.hop_size = hop_size
        self.dsp_fallback = SpectralSubtractor(sample_rate=sample_rate, fft_size=frame_size)
        self.crossfader = RaisedCosineEqualPowerCrossfader(sample_rate=sample_rate)
        self.meter_filter = BiquadButterworthHighPass40Hz()
        self.neural_enabled = False
        self.fallback_engaged = False

    def process_block(self, in_samples: np.ndarray, bypass: bool = False) -> Tuple[np.ndarray, dict]:
        start_ns = time.perf_counter_ns()
        if bypass:
            out_audio = in_samples.copy()
            meter_samples = self.meter_filter.process_frame(out_audio)
            rms_out = float(20.0 * np.log10(max(1e-5, np.sqrt(np.mean(meter_samples**2)))))
            return out_audio, {
                "rms_out_db": rms_out,
                "process_time_ms": (time.perf_counter_ns() - start_ns) / 1e6,
                "engine": "bypass",
            }

        # Fallback DSP baseline execution
        isolated_audio = self.dsp_fallback.process_block(in_samples)
        meter_audio = self.meter_filter.process_frame(isolated_audio)

        rms_in = float(20.0 * np.log10(max(1e-5, np.sqrt(np.mean(in_samples**2)))))
        rms_out = float(20.0 * np.log10(max(1e-5, np.sqrt(np.mean(meter_audio**2)))))

        telemetry = {
            "rms_in_db": rms_in,
            "rms_out_db": rms_out,
            "reduction_db": max(0.0, rms_in - rms_out),
            "process_time_ms": (time.perf_counter_ns() - start_ns) / 1e6,
            "engine": "classical_dsp",
        }
        return isolated_audio, telemetry
