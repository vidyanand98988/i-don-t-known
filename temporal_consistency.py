import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Optional, Tuple


class TemporalConsistencyModel:
    def __init__(self, num_frames: int = 32, height: int = 512, width: int = 512):
        self.num_frames = num_frames
        self.height = height
        self.width = width
        self.flow_estimator = OpticalFlowEstimator()
        self.warp_layer = WarpLayer()
        self.consistency_refiner = TemporalRefiner()

    def enforce_consistency(self, frames: torch.Tensor) -> torch.Tensor:
        refined_frames = []
        refined_frames.append(frames[0])

        for i in range(1, len(frames)):
            prev_frame = frames[i - 1].unsqueeze(0)
            curr_frame = frames[i].unsqueeze(0)
            warped, flow = self.flow_estimator(prev_frame, curr_frame)
            corrected = self._blend_frames(curr_frame, warped, flow)
            refined_frames.append(corrected.squeeze(0))

        result = torch.stack(refined_frames)
        result = self.consistency_refiner(result)
        return result

    def _blend_frames(
        self, curr: torch.Tensor, warped: torch.Tensor, flow: torch.Tensor
    ) -> torch.Tensor:
        flow_mag = torch.norm(flow, dim=1, keepdim=True)
        flow_weight = torch.sigmoid(10.0 - flow_mag * 5.0)
        alpha = 0.7 + 0.3 * flow_weight
        return alpha * curr + (1 - alpha) * warped

    def compute_temporal_loss(self, frames: torch.Tensor) -> torch.Tensor:
        loss = 0.0
        for i in range(1, len(frames)):
            flow = self.flow_estimator.compute_flow(
                frames[i - 1].unsqueeze(0), frames[i].unsqueeze(0)
            )
            warped = self.warp_layer(frames[i - 1].unsqueeze(0), flow)
            loss += F.l1_loss(warped.squeeze(0), frames[i])
        return loss / (len(frames) - 1)


class OpticalFlowEstimator(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(6, 64, kernel_size=7, padding=3)
        self.conv2 = nn.Conv2d(64, 128, kernel_size=5, padding=2)
        self.conv3 = nn.Conv2d(128, 256, kernel_size=5, padding=2)
        self.conv4 = nn.Conv2d(256, 512, kernel_size=3, padding=1)
        self.conv5 = nn.Conv2d(512, 256, kernel_size=3, padding=1)
        self.conv6 = nn.Conv2d(256, 128, kernel_size=3, padding=1)
        self.conv7 = nn.Conv2d(128, 2, kernel_size=3, padding=1)
        self.relu = nn.LeakyReLU(0.1)

    def forward(self, frame1: torch.Tensor, frame2: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        x = torch.cat([frame1, frame2], dim=1)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = self.relu(self.conv4(x))
        x = self.relu(self.conv5(x))
        x = self.relu(self.conv6(x))
        flow = self.conv7(x)

        warped = self._warp(frame1, flow)
        return warped, flow

    def compute_flow(self, frame1: torch.Tensor, frame2: torch.Tensor) -> torch.Tensor:
        x = torch.cat([frame1, frame2], dim=1)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = self.relu(self.conv4(x))
        x = self.relu(self.conv5(x))
        x = self.relu(self.conv6(x))
        flow = self.conv7(x)
        return flow

    def _warp(self, x: torch.Tensor, flow: torch.Tensor) -> torch.Tensor:
        B, C, H, W = x.shape
        grid_y, grid_x = torch.meshgrid(
            torch.arange(H, device=x.device),
            torch.arange(W, device=x.device),
            indexing='ij',
        )
        grid_x = grid_x.float() + flow[:, 0, :, :]
        grid_y = grid_y.float() + flow[:, 1, :, :]
        grid_x = 2.0 * grid_x / (W - 1) - 1.0
        grid_y = 2.0 * grid_y / (H - 1) - 1.0
        grid = torch.stack([grid_x, grid_y], dim=-1)
        return F.grid_sample(x, grid, mode='bilinear', padding_mode='border', align_corners=True)


class WarpLayer(nn.Module):
    def forward(self, x: torch.Tensor, flow: torch.Tensor) -> torch.Tensor:
        B, C, H, W = x.shape
        grid_y, grid_x = torch.meshgrid(
            torch.arange(H, device=x.device),
            torch.arange(W, device=x.device),
            indexing='ij',
        )
        grid_x = grid_x.float() + flow[:, 0, :, :]
        grid_y = grid_y.float() + flow[:, 1, :, :]
        grid_x = 2.0 * grid_x / (W - 1) - 1.0
        grid_y = 2.0 * grid_y / (H - 1) - 1.0
        grid = torch.stack([grid_x, grid_y], dim=-1)
        return F.grid_sample(x, grid, mode='bilinear', padding_mode='border', align_corners=True)


class TemporalRefiner(nn.Module):
    def __init__(self, channels: int = 3, num_frames: int = 32):
        super().__init__()
        self.conv3d_1 = nn.Conv3d(channels, 32, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.conv3d_2 = nn.Conv3d(32, 32, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.conv3d_3 = nn.Conv3d(32, channels, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.relu = nn.ReLU()

    def forward(self, frames: torch.Tensor) -> torch.Tensor:
        if frames.dim() == 4:
            frames = frames.unsqueeze(0)
        if frames.dim() == 3:
            frames = frames.unsqueeze(0).unsqueeze(0)

        if frames.dim() == 5:
            x = frames.permute(0, 4, 1, 2, 3)
        else:
            x = frames

        x = self.relu(self.conv3d_1(x))
        x = self.relu(self.conv3d_2(x))
        x = self.conv3d_3(x)

        if frames.dim() == 5:
            x = x.permute(0, 2, 3, 4, 1)

        if frames.shape[0] == 1:
            x = x.squeeze(0)
        return x


class FrameInterpolator:
    def __init__(self):
        self.flow_estimator = OpticalFlowEstimator()

    def interpolate_frames(
        self, frame1: torch.Tensor, frame2: torch.Tensor, num_interp: int = 1
    ) -> List[torch.Tensor]:
        frames = [frame1]
        with torch.no_grad():
            flow_12 = self.flow_estimator.compute_flow(
                frame1.unsqueeze(0), frame2.unsqueeze(0)
            )
            flow_21 = self.flow_estimator.compute_flow(
                frame2.unsqueeze(0), frame1.unsqueeze(0)
            )

            for i in range(1, num_interp + 1):
                t = i / (num_interp + 1)
                flow_fwd = flow_12 * t
                flow_bwd = flow_21 * (1 - t)

                warped_1 = self._warp(frame1.unsqueeze(0), flow_fwd * t)
                warped_2 = self._warp(frame2.unsqueeze(0), flow_bwd * (1 - t))

                interp = (1 - t) * warped_1 + t * warped_2
                frames.append(interp.squeeze(0))
        frames.append(frame2)
        return frames

    def _warp(self, x: torch.Tensor, flow: torch.Tensor) -> torch.Tensor:
        B, C, H, W = x.shape
        grid_y, grid_x = torch.meshgrid(
            torch.arange(H, device=x.device),
            torch.arange(W, device=x.device),
            indexing='ij',
        )
        grid_x = grid_x.float() + flow[:, 0, :, :]
        grid_y = grid_y.float() + flow[:, 1, :, :]
        grid_x = 2.0 * grid_x / (W - 1) - 1.0
        grid_y = 2.0 * grid_y / (H - 1) - 1.0
        grid = torch.stack([grid_x, grid_y], dim=-1)
        return F.grid_sample(x, grid, mode='bilinear', padding_mode='border', align_corners=True)
