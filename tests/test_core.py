"""
Pellicle Audio Core - Comprehensive Verification Test Suite.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-00000000001a | 2026-12-26T06:09:00Z
"""

import numpy as np
from pathlib import Path
from modalities.common.ring_buffer import LockFreeAudioRingBuffer
from modalities.common.resampler import PolyphaseSincResampler
from modalities.common.crossfade import RaisedCosineEqualPowerCrossfader
from modalities.common.dsp_spectral import SpectralSubtractor
from modalities.common.rumble_filter import BiquadButterworthHighPass40Hz
from package.build_desktop import AstTkinterAuditor


def test_ring_buffer_fifo():
    rb = LockFreeAudioRingBuffer(capacity=512)
    data = np.arange(256, dtype=np.float32) / 256.0
    assert rb.write(data) == 256
    out = np.zeros(256, dtype=np.float32)
    assert rb.read(out) == 256
    np.testing.assert_allclose(data, out)


def test_polyphase_resampler():
    resampler = PolyphaseSincResampler(in_rate=44100, out_rate=48000)
    samples = np.sin(np.linspace(0, 10, 441, dtype=np.float32))
    out = resampler.resample(samples)
    assert len(out) == 480


def test_spectral_subtractor():
    dsp = SpectralSubtractor(sample_rate=48000, fft_size=512)
    noisy = np.random.uniform(-0.1, 0.1, 512).astype(np.float32)
    filtered = dsp.process_block(noisy)
    assert len(filtered) == 512
    assert not np.isnan(filtered).any()


def test_rumble_filter():
    filt = BiquadButterworthHighPass40Hz()
    sig = np.sin(2 * np.pi * 20.0 * np.linspace(0, 1, 48000, dtype=np.float32))
    out = filt.process_frame(sig)
    att = 10 * np.log10(np.mean(sig[24000:]**2) / max(1e-8, np.mean(out[24000:]**2)))
    assert att >= 24.0


def test_ast_tkinter_prohibition():
    auditor = AstTkinterAuditor(Path("."))
    audited = auditor.audit()
    assert len(audited) > 0
