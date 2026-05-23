import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Tuple


class GANUpscalingModel:
    def __init__(self, device: str = "cuda", scale_factor: int = 4):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.scale_factor = scale_factor
        self.generator = UpscaleGenerator(scale_factor).to(self.device)
        self.discriminator = PatchGANDiscriminator().to(self.device)
        self.generator.eval()

    def upscale(self, frames: torch.Tensor) -> torch.Tensor:
        with torch.no_grad():
            if frames.dim() == 4:
                frames = frames.unsqueeze(0)
            upscaled = self.generator(frames.to(self.device))
            return upscaled

    def upscale_frame(self, frame: torch.Tensor) -> torch.Tensor:
        with torch.no_grad():
            if frame.dim() == 3:
                frame = frame.unsqueeze(0)
            if frame.dim() == 2:
                frame = frame.unsqueeze(0).unsqueeze(0).repeat(1, 3, 1, 1)
            return self.generator(frame.to(self.device))

    def train_step(
        self,
        low_res: torch.Tensor,
        high_res: torch.Tensor,
        optimizer_g: torch.optim.Optimizer,
        optimizer_d: torch.optim.Optimizer,
        lambda_adv: float = 0.01,
        lambda_pixel: float = 1.0,
        lambda_perceptual: float = 0.1,
    ) -> dict:
        fake = self.generator(low_res)

        real_pred = self.discriminator(high_res)
        fake_pred = self.discriminator(fake.detach())

        d_loss_real = F.binary_cross_entropy_with_logits(real_pred, torch.ones_like(real_pred))
        d_loss_fake = F.binary_cross_entropy_with_logits(fake_pred, torch.zeros_like(fake_pred))
        d_loss = (d_loss_real + d_loss_fake) * 0.5

        optimizer_d.zero_grad()
        d_loss.backward()
        optimizer_d.step()

        fake_pred = self.discriminator(fake)
        g_adv_loss = F.binary_cross_entropy_with_logits(fake_pred, torch.ones_like(fake_pred))
        g_pixel_loss = F.l1_loss(fake, high_res)
        g_loss = lambda_adv * g_adv_loss + lambda_pixel * g_pixel_loss

        optimizer_g.zero_grad()
        g_loss.backward()
        optimizer_g.step()

        return {
            "d_loss": d_loss.item(),
            "g_loss": g_loss.item(),
            "g_adv": g_adv_loss.item(),
            "g_pixel": g_pixel_loss.item(),
        }


class ResidualBlock(nn.Module):
    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.bn2(self.conv2(x))
        return x + residual


class UpscaleGenerator(nn.Module):
    def __init__(self, scale_factor: int = 4, num_channels: int = 3, num_features: int = 64):
        super().__init__()
        self.scale_factor = scale_factor
        num_upscale = int(np.log2(scale_factor))

        self.conv1 = nn.Conv2d(num_channels, num_features, 9, padding=4)
        self.relu = nn.ReLU(inplace=True)

        res_blocks = [ResidualBlock(num_features) for _ in range(16)]
        self.res_blocks = nn.Sequential(*res_blocks)

        self.conv2 = nn.Conv2d(num_features, num_features, 3, padding=1)
        self.bn2 = nn.BatchNorm2d(num_features)

        upscale_layers = []
        for _ in range(num_upscale):
            upscale_layers.extend([
                nn.Conv2d(num_features, num_features * 4, 3, padding=1),
                nn.PixelShuffle(2),
                nn.ReLU(inplace=True),
            ])
        self.upscale = nn.Sequential(*upscale_layers)

        self.conv3 = nn.Conv2d(num_features, num_channels, 9, padding=4)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x1 = self.relu(self.conv1(x))
        x = self.res_blocks(x1)
        x = self.bn2(self.conv2(x))
        x = x + x1
        x = self.upscale(x)
        x = torch.tanh(self.conv3(x))
        return x


class PatchGANDiscriminator(nn.Module):
    def __init__(self, in_channels: int = 3, num_features: int = 64):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(in_channels, num_features, 4, stride=2, padding=1),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(num_features, num_features * 2, 4, stride=2, padding=1),
            nn.BatchNorm2d(num_features * 2),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(num_features * 2, num_features * 4, 4, stride=2, padding=1),
            nn.BatchNorm2d(num_features * 4),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(num_features * 4, num_features * 8, 4, stride=1, padding=1),
            nn.BatchNorm2d(num_features * 8),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(num_features * 8, 1, 4, stride=1, padding=1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.layers(x)
