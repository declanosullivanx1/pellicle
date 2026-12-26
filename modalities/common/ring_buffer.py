"""
Lock-Free SPSC Circular Buffer with NaN/Inf Float32 Clamping.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000009 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import numpy as np


class LockFreeAudioRingBuffer:
    def __init__(self, capacity: int = 65536) -> None:
        if capacity <= 0 or (capacity & (capacity - 1)) != 0:
            raise ValueError(f"Capacity must be positive power of two: {capacity}")
        self.capacity = capacity
        self.mask = capacity - 1
        self._buffer = np.zeros(self.capacity, dtype=np.float32)
        self._write_head = 0
        self._read_head = 0
        self.xrun_count = 0

    @property
    def available_read(self) -> int:
        return self._write_head - self._read_head

    @property
    def available_write(self) -> int:
        return self.capacity - (self._write_head - self._read_head)

    def write(self, samples: np.ndarray) -> int:
        count = len(samples)
        if count == 0:
            return 0
        avail = self.available_write
        if count > avail:
            self.xrun_count += 1
            count = avail
            if count == 0:
                return 0

        clean = np.nan_to_num(samples[:count], nan=0.0, posinf=1.0, neginf=-1.0)
        clean = np.clip(clean, -1.0, 1.0)

        start_idx = self._write_head & self.mask
        first_chunk = min(count, self.capacity - start_idx)
        second_chunk = count - first_chunk

        self._buffer[start_idx : start_idx + first_chunk] = clean[:first_chunk]
        if second_chunk > 0:
            self._buffer[0:second_chunk] = clean[first_chunk:count]

        self._write_head += count
        return count

    def read(self, out_buffer: np.ndarray) -> int:
        count = len(out_buffer)
        if count == 0:
            return 0
        avail = self.available_read
        if count > avail:
            self.xrun_count += 1
            out_buffer[max(0, avail):] = 0.0
            count = max(0, avail)
            if count == 0:
                return 0

        start_idx = self._read_head & self.mask
        first_chunk = min(count, self.capacity - start_idx)
        second_chunk = count - first_chunk

        out_buffer[:first_chunk] = self._buffer[start_idx : start_idx + first_chunk]
        if second_chunk > 0:
            out_buffer[first_chunk:count] = self._buffer[0:second_chunk]

        self._read_head += count
        return count

    def reset(self) -> None:
        self._write_head = 0
        self._read_head = 0
        self._buffer.fill(0.0)
