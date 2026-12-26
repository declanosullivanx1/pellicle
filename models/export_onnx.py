"""
ONNX Streaming Session Exporter.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000016 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
from pathlib import Path
import torch
from models.dtln_model import CausalDTLNBlock


def export_onnx(out_path: str = "models/dtln_quantized_stream.onnx") -> Path:
    dest = Path(out_path).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    model = CausalDTLNBlock()
    model.eval()

    dummy_mag = torch.zeros(1, 1, 257, dtype=torch.float32)
    dummy_h = torch.zeros(2, 1, 128, dtype=torch.float32)
    dummy_c = torch.zeros(2, 1, 128, dtype=torch.float32)

    torch.onnx.export(
        model,
        (dummy_mag, dummy_h, dummy_c),
        str(dest),
        input_names=["mag_frame", "h_in", "c_in"],
        output_names=["mask", "h_out", "c_out"],
        opset_version=17,
    )
    return dest


if __name__ == "__main__":
    export_onnx()
