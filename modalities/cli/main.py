"""
Headless CLI Stream Processor.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000012 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import argparse
import signal
import sys
import time
from pathlib import Path
import numpy as np
from modalities.common.ring_buffer import LockFreeAudioRingBuffer
from modalities.common.dsp_spectral import SpectralSubtractor


def main() -> None:
    parser = argparse.ArgumentParser(description="Pellicle Audio Core CLI")
    parser.add_argument("--buffer-size", type=int, default=256)
    parser.add_argument("--duration", type=int, default=None)
    parser.add_argument("--strength", type=float, default=0.85)
    args = parser.parse_args()

    if args.buffer_size <= 0 or (args.buffer_size & (args.buffer_size - 1)) != 0:
        sys.stderr.write(f"ERR-05: Buffer size must be power of two: {args.buffer_size}\n")
        sys.exit(2)

    sys.stdout.write(f"[INFO] Initializing Pellicle CLI ({args.buffer_size} samples).\n")
    ring = LockFreeAudioRingBuffer(capacity=65536)
    dsp = SpectralSubtractor(sample_rate=48000, fft_size=512)

    stop = False
    def sig_handler(sig, frame):
        nonlocal stop
        stop = True
    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    block_time = args.buffer_size / 48000.0
    elapsed = 0.0
    in_chunk = np.zeros(args.buffer_size, dtype=np.float32)
    out_chunk = np.zeros(args.buffer_size, dtype=np.float32)

    sys.stdout.write("[SUCCESS] Engine loop active. Press Ctrl+C to terminate.\n")
    while not stop:
        t0 = time.perf_counter()
        # Synthetic stream simulation
        in_chunk[:] = 0.1 * np.sin(2 * np.pi * 440 * np.linspace(elapsed, elapsed + block_time, args.buffer_size))
        ring.write(in_chunk)
        ring.read(out_chunk)
        filtered = dsp.process_block(out_chunk)
        elapsed += block_time

        if args.duration and elapsed >= args.duration:
            break
        rem = block_time - (time.perf_counter() - t0)
        if rem > 0:
            time.sleep(rem)

    sys.stdout.write("[INFO] Stream terminated cleanly. Exit code 0.\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
