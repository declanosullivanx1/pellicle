"""
Streaming Causal DTLN PyTorch Neural Architecture.
SemVer: 1.0.0 | UUIDv7: 019b5ce4-0670-71a0-8a11-000000000015 | 2026-12-26T06:09:00Z
"""

from __future__ import annotations
import torch
import torch.nn as nn


class InstantaneousLayerNorm(nn.Module):
    def __init__(self, channels: int, eps: float = 1e-7) -> None:
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(1, 1, channels))
        self.beta = nn.Parameter(torch.zeros(1, 1, channels))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        mean = x.mean(dim=-1, keepdim=True)
        var = x.var(dim=-1, keepdim=True, unbiased=False)
        return ((x - mean) / torch.sqrt(var + self.eps)) * self.gamma + self.beta


class CausalDTLNBlock(nn.Module):
    def __init__(self, num_bins: int = 257, hidden_size: int = 128, num_layers: int = 2) -> None:
        super().__init__()
        self.norm1 = InstantaneousLayerNorm(num_bins)
        self.lstm1 = nn.LSTM(num_bins, hidden_size, num_layers=num_layers, batch_first=True)
        self.fc1 = nn.Linear(hidden_size, num_bins)
        self.mask_act = nn.Sigmoid()

    def forward_step(self, mag_frame: torch.Tensor, h1: torch.Tensor, c1: torch.Tensor):
        x = self.norm1(mag_frame)
        out, (nh1, nc1) = self.lstm1(x, (h1, c1))
        mask = self.mask_act(self.fc1(out))
        return mask, nh1, nc1
