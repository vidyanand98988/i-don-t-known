import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Optional, Tuple, List
import math


class AttentionLayer(nn.Module):
    def __init__(self, dim: int, num_heads: int = 8, dropout: float = 0.1):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = dim // num_heads
        self.scale = self.head_dim ** -0.5

        self.qkv = nn.Linear(dim, dim * 3, bias=False)
        self.proj = nn.Linear(dim, dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        B, N, C = x.shape
        qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, self.head_dim)
        qkv = qkv.permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]

        attn = (q @ k.transpose(-2, -1)) * self.scale
        if mask is not None:
            attn = attn.masked_fill(mask == 0, float('-inf'))
        attn = attn.softmax(dim=-1)
        attn = self.dropout(attn)

        x = (attn @ v).transpose(1, 2).reshape(B, N, C)
        x = self.proj(x)
        return x


class TemporalAttentionLayer(nn.Module):
    def __init__(self, dim: int, num_heads: int = 8, max_frames: int = 64):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = dim // num_heads
        self.scale = self.head_dim ** -0.5
        self.max_frames = max_frames

        self.qkv = nn.Linear(dim, dim * 3, bias=False)
        self.proj = nn.Linear(dim, dim)
        self.pos_encoding = nn.Parameter(torch.randn(1, max_frames, dim) * 0.02)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, F, H, W, C = x.shape
        x_flat = x.reshape(B * H * W, F, C)
        x_flat = x_flat + self.pos_encoding[:, :F, :]

        qkv = self.qkv(x_flat).reshape(B * H * W, F, 3, self.num_heads, self.head_dim)
        qkv = qkv.permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]

        attn = (q @ k.transpose(-2, -1)) * self.scale
        attn = attn.softmax(dim=-1)

        out = (attn @ v).transpose(1, 2).reshape(B * H * W, F, C)
        out = self.proj(out)
        out = out.reshape(B, H, W, F, C).permute(0, 3, 1, 2, 4)
        return out


class SpatialTransformerBlock(nn.Module):
    def __init__(self, dim: int, num_heads: int = 8, mlp_ratio: float = 4.0, dropout: float = 0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.attn = AttentionLayer(dim, num_heads, dropout)
        self.norm2 = nn.LayerNorm(dim)
        mlp_hidden = int(dim * mlp_ratio)
        self.mlp = nn.Sequential(
            nn.Linear(dim, mlp_hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mlp_hidden, dim),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        x = x + self.attn(self.norm1(x), mask)
        x = x + self.mlp(self.norm2(x))
        return x


class TemporalTransformerBlock(nn.Module):
    def __init__(self, dim: int, num_heads: int = 8, mlp_ratio: float = 4.0, max_frames: int = 64):
        super().__init__()
        self.norm1 = nn.LayerNorm(dim)
        self.temporal_attn = TemporalAttentionLayer(dim, num_heads, max_frames)
        self.norm2 = nn.LayerNorm(dim)
        mlp_hidden = int(dim * mlp_ratio)
        self.mlp = nn.Sequential(
            nn.Linear(dim, mlp_hidden),
            nn.GELU(),
            nn.Linear(mlp_hidden, dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, F, H, W, C = x.shape
        shortcut = x
        x_norm = self.norm1(x)
        x = self.temporal_attn(x_norm)
        x = shortcut + x

        x_flat = x.reshape(B, F, H * W, C)
        x_flat = x_flat + self.mlp(self.norm2(x_flat))
        x = x_flat.reshape(B, F, H, W, C)
        return x


class DiffusionTransformer3D(nn.Module):
    def __init__(
        self,
        in_channels: int = 4,
        out_channels: int = 4,
        latent_dim: int = 1280,
        num_frames: int = 32,
        height: int = 64,
        width: int = 64,
        num_spatial_layers: int = 12,
        num_temporal_layers: int = 4,
        num_heads: int = 16,
    ):
        super().__init__()
        self.latent_dim = latent_dim
        self.num_frames = num_frames
        self.height = height
        self.width = width

        self.input_proj = nn.Conv2d(in_channels, latent_dim, kernel_size=3, padding=1)

        self.spatial_blocks = nn.ModuleList([
            SpatialTransformerBlock(latent_dim, num_heads) for _ in range(num_spatial_layers)
        ])

        self.temporal_blocks = nn.ModuleList([
            TemporalTransformerBlock(latent_dim, num_heads // 2, max_frames=num_frames) for _ in range(num_temporal_layers)
        ])

        self.time_embed = nn.Sequential(
            nn.Linear(256, latent_dim * 2),
            nn.SiLU(),
            nn.Linear(latent_dim * 2, latent_dim),
        )

        self.cross_attn = nn.ModuleList([
            AttentionLayer(latent_dim, num_heads) for _ in range(num_spatial_layers)
        ])

        self.output_proj = nn.Conv2d(latent_dim, out_channels, kernel_size=3, padding=1)

    def forward(
        self,
        latents: torch.Tensor,
        timestep: torch.Tensor,
        encoder_hidden_states: torch.Tensor,
    ) -> torch.Tensor:
        B, C, F, H, W = latents.shape
        time_emb = self._timestep_embedding(timestep, 256)

        x = latents.permute(0, 2, 1, 3, 4).reshape(B * F, C, H, W)
        x = self.input_proj(x)
        _, C, H, W = x.shape
        x = x.reshape(B, F, C, H, W)

        for i in range(len(self.spatial_blocks)):
            x_flat = x.reshape(B * F, C, H * W).transpose(1, 2)
            x_flat = self.spatial_blocks[i](x_flat)
            x = x_flat.transpose(1, 2).reshape(B, F, C, H, W)

            if i < len(self.cross_attn):
                context = encoder_hidden_states.unsqueeze(1).expand(-1, F, -1, -1)
                context = context.reshape(B * F, -1, context.shape[-1])
                x_ca = x_flat + self.cross_attn[i](x_flat, context)
                x = x_ca.transpose(1, 2).reshape(B, F, C, H, W)

        for temporal_block in self.temporal_blocks:
            x = temporal_block(x)

        x = x.reshape(B * F, C, H, W)
        x = self.output_proj(x)
        x = x.reshape(B, F, -1, H, W).permute(0, 2, 1, 3, 4)
        return x

    def _timestep_embedding(self, timestep: torch.Tensor, dim: int) -> torch.Tensor:
        half = dim // 2
        freqs = torch.exp(-math.log(10000) * torch.arange(0, half, dtype=torch.float32) / half).to(timestep.device)
        args = timestep[:, None].float() * freqs[None, :]
        embedding = torch.cat([torch.cos(args), torch.sin(args)], dim=-1)
        if dim % 2:
            embedding = torch.cat([embedding, torch.zeros_like(embedding[:, :1])], dim=-1)
        return embedding


class DiffusionTransformerModel:
    def __init__(self, device: str = "cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.model = DiffusionTransformer3D(
            in_channels=4,
            out_channels=4,
            latent_dim=1280,
            num_frames=32,
            height=64,
            width=64,
        ).to(self.device)
        self.model.eval()

    def generate_frames(
        self,
        latents: torch.Tensor,
        timesteps: torch.Tensor,
        encoder_hidden_states: torch.Tensor,
    ) -> torch.Tensor:
        with torch.no_grad():
            for t in timesteps:
                t_batch = t.expand(latents.shape[0]).to(self.device)
                noise_pred = self.model(latents, t_batch, encoder_hidden_states)
                latents = self._denoise_step(latents, noise_pred, t)
        return latents

    def _denoise_step(
        self, latents: torch.Tensor, noise_pred: torch.Tensor, t: torch.Tensor
    ) -> torch.Tensor:
        alpha = 0.5
        return latents - alpha * noise_pred
