import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Optional, Tuple


class LipSyncModel:
    def __init__(self, device: str = "cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.audio_encoder = AudioEncoder().to(self.device)
        self.face_generator = FaceGenerator().to(self.device)
        self.sync_net = SyncNet().to(self.device)

    def sync_lips(
        self,
        frames: torch.Tensor,
        audio_features: torch.Tensor,
        face_landmarks: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        with torch.no_grad():
            audio_emb = self.audio_encoder(audio_features.to(self.device))

            B, F, C, H, W = frames.shape
            synced_frames = []

            for i in range(F):
                frame = frames[:, i, :, :, :]
                audio_for_frame = audio_emb[:, i:i+1, :]

                mouth_region = self._extract_mouth_region(frame, face_landmarks[:, i] if face_landmarks is not None else None)
                synced_mouth = self.face_generator(mouth_region, audio_for_frame)
                synced_frame = self._composite_mouth(frame, synced_mouth, face_landmarks[:, i] if face_landmarks is not None else None)
                synced_frames.append(synced_frame)

            return torch.stack(synced_frames, dim=1)

    def _extract_mouth_region(
        self, frame: torch.Tensor, landmarks: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        if landmarks is not None:
            mouth_center_y = int(landmarks[0, 66, 1].item())
            mouth_center_x = int(landmarks[0, 66, 0].item())
            crop_size = 64
            y1 = max(0, mouth_center_y - crop_size)
            y2 = min(frame.shape[2], mouth_center_y + crop_size)
            x1 = max(0, mouth_center_x - crop_size)
            x2 = min(frame.shape[3], mouth_center_x + crop_size)
            return frame[:, :, y1:y2, x1:x2]
        return frame[:, :, H//2-32:H//2+32, W//2-32:W//2+32]

    def _composite_mouth(
        self,
        frame: torch.Tensor,
        synced_mouth: torch.Tensor,
        landmarks: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        if landmarks is not None:
            mouth_center_y = int(landmarks[0, 66, 1].item())
            mouth_center_x = int(landmarks[0, 66, 0].item())
            crop_size = 64
            y1 = max(0, mouth_center_y - crop_size)
            y2 = min(frame.shape[2], mouth_center_y + crop_size)
            x1 = max(0, mouth_center_x - crop_size)
            x2 = min(frame.shape[3], mouth_center_x + crop_size)

            mouth_h = y2 - y1
            mouth_w = x2 - x1
            resized = F.interpolate(synced_mouth, size=(mouth_h, mouth_w), mode='bilinear')

            blend_mask = torch.ones_like(resized)
            frame[:, :, y1:y2, x1:x2] = frame[:, :, y1:y2, x1:x2] * (1 - blend_mask) + resized * blend_mask
        return frame

    def compute_sync_loss(
        self, frames: torch.Tensor, audio_features: torch.Tensor
    ) -> torch.Tensor:
        audio_emb = self.audio_encoder(audio_features.to(self.device))
        B, F, C, H, W = frames.shape
        total_loss = 0.0
        for i in range(F):
            frame = frames[:, i, :, :, :]
            sync_pred = self.sync_net(frame, audio_emb[:, i, :])
            total_loss += F.binary_cross_entropy_with_logits(
                sync_pred, torch.ones_like(sync_pred)
            )
        return total_loss / F


class AudioEncoder(nn.Module):
    def __init__(self, input_dim: int = 80, hidden_dim: int = 512, num_layers: int = 3):
        super().__init__()
        self.conv1 = nn.Conv1d(input_dim, hidden_dim, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(hidden_dim, hidden_dim, kernel_size=3, padding=1)
        self.conv3 = nn.Conv1d(hidden_dim, hidden_dim, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.proj = nn.Linear(hidden_dim, hidden_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.dim() == 2:
            x = x.unsqueeze(0)

        x = x.permute(0, 2, 1)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = x.permute(0, 2, 1)
        x = self.proj(x)
        return x


class FaceGenerator(nn.Module):
    def __init__(self, in_channels: int = 3, audio_dim: int = 512):
        super().__init__()
        self.audio_proj = nn.Linear(audio_dim, 256 * 4 * 4)

        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(256, 128, 4, stride=2, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.ConvTranspose2d(32, in_channels, 4, stride=2, padding=1),
            nn.Tanh(),
        )

    def forward(self, face: torch.Tensor, audio: torch.Tensor) -> torch.Tensor:
        audio_flat = audio.squeeze(1)
        audio_feat = self.audio_proj(audio_flat).reshape(-1, 256, 4, 4)
        out = self.decoder(audio_feat)
        return out


class SyncNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.face_conv = nn.Sequential(
            nn.Conv2d(3, 64, 5, stride=2, padding=2),
            nn.ReLU(),
            nn.Conv2d(64, 128, 5, stride=2, padding=2),
            nn.ReLU(),
            nn.Conv2d(128, 256, 5, stride=2, padding=2),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(1),
        )
        self.audio_fc = nn.Linear(512, 256)
        self.joint_fc = nn.Sequential(
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
        )

    def forward(self, face: torch.Tensor, audio: torch.Tensor) -> torch.Tensor:
        face_feat = self.face_conv(face).squeeze(-1).squeeze(-1)
        audio_feat = self.audio_fc(audio)
        combined = torch.cat([face_feat, audio_feat], dim=-1)
        return self.joint_fc(combined)
