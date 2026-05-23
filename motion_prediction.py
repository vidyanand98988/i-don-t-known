import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class MotionPath:
    positions: List[Tuple[float, float, float]]
    velocities: List[Tuple[float, float, float]]
    accelerations: List[Tuple[float, float, float]]
    rotations: List[Tuple[float, float, float]]
    timestamps: List[float]


class MotionPredictionModel:
    def __init__(self, num_frames: int = 32, device: str = "cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.num_frames = num_frames
        self.motion_encoder = MotionEncoder().to(self.device)
        self.trajectory_predictor = TrajectoryPredictor(num_frames).to(self.device)
        self.physics_simulator = PhysicsSimulator()
        self.motion_smoother = MotionSmoother()

    def predict_motion(
        self,
        initial_frame: torch.Tensor,
        scene_features: torch.Tensor,
        camera_params: dict,
        num_frames: Optional[int] = None,
    ) -> MotionPath:
        n = num_frames or self.num_frames

        motion_features = self.motion_encoder(initial_frame.unsqueeze(0).to(self.device))

        camera_encoding = self._encode_camera_params(camera_params)
        combined = torch.cat([motion_features, scene_features.unsqueeze(0), camera_encoding], dim=-1)

        trajectory = self.trajectory_predictor(combined, n)

        positions, velocities, accelerations, rotations = self._decode_trajectory(trajectory)

        positions = self.physics_simulator.simulate(positions, velocities)
        positions = self.motion_smoother.smooth(positions)

        timestamps = list(range(n))

        return MotionPath(
            positions=[(p[0], p[1], p[2]) for p in positions],
            velocities=[(v[0], v[1], v[2]) for v in velocities],
            accelerations=[(a[0], a[1], a[2]) for a in accelerations],
            rotations=[(r[0], r[1], r[2]) for r in rotations],
            timestamps=timestamps,
        )

    def _encode_camera_params(self, params: dict) -> torch.Tensor:
        encoding = torch.zeros(16, device=self.device)
        if "position" in params:
            pos = params["position"]
            encoding[0:3] = torch.tensor([pos.get("x", 0), pos.get("y", 0), pos.get("z", 0)])
        if "target" in params:
            tgt = params["target"]
            encoding[3:6] = torch.tensor([tgt.get("x", 0), tgt.get("y", 0), tgt.get("z", 0)])
        if "movement" in params:
            movement_map = {
                "static": 0, "dolly": 1, "track": 2, "pan": 3,
                "tilt": 4, "crane": 5, "handheld": 6, "orbit": 7,
            }
            encoding[6] = movement_map.get(params["movement"], 0)
        if "speed" in params:
            encoding[7] = params["speed"]
        return encoding.unsqueeze(0)

    def _decode_trajectory(self, trajectory: torch.Tensor) -> Tuple:
        trajectory = trajectory.squeeze(0).cpu().numpy()
        n = trajectory.shape[0]
        positions = [(trajectory[i, 0], trajectory[i, 1], trajectory[i, 2]) for i in range(n)]
        velocities = [(trajectory[i, 3], trajectory[i, 4], trajectory[i, 5]) for i in range(n)]
        accelerations = [(trajectory[i, 6], trajectory[i, 7], trajectory[i, 8]) for i in range(n)]
        rotations = [(trajectory[i, 9], trajectory[i, 10], trajectory[i, 11]) for i in range(n)]
        return positions, velocities, accelerations, rotations

    def compute_optical_flow_from_motion(
        self, motion_path: MotionPath, height: int, width: int
    ) -> torch.Tensor:
        flows = []
        for i in range(len(motion_path.positions) - 1):
            dx = motion_path.positions[i + 1][0] - motion_path.positions[i][0]
            dy = motion_path.positions[i + 1][1] - motion_path.positions[i][1]
            flow = torch.zeros(2, height, width)
            flow[0] = dx * 10
            flow[1] = dy * 10
            flows.append(flow)
        return torch.stack(flows)


class MotionEncoder(nn.Module):
    def __init__(self, input_channels: int = 3, output_dim: int = 512):
        super().__init__()
        self.conv1 = nn.Conv2d(input_channels, 32, kernel_size=7, stride=2, padding=3)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=5, stride=2, padding=2)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, stride=2, padding=1)
        self.conv4 = nn.Conv2d(128, 256, kernel_size=3, stride=2, padding=1)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(256, output_dim)
        self.relu = nn.LeakyReLU(0.2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = self.relu(self.conv4(x))
        x = self.pool(x).squeeze(-1).squeeze(-1)
        x = self.fc(x)
        return x


class TrajectoryPredictor(nn.Module):
    def __init__(self, num_frames: int = 32, latent_dim: int = 1024):
        super().__init__()
        self.num_frames = num_frames
        self.num_queries = num_frames

        self.input_proj = nn.Linear(latent_dim, latent_dim)

        self.transformer = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(
                d_model=latent_dim,
                nhead=8,
                dim_feedforward=latent_dim * 4,
                dropout=0.1,
                batch_first=True,
            ),
            num_layers=6,
        )

        self.query_embed = nn.Parameter(torch.randn(1, self.num_queries, latent_dim))
        self.output_proj = nn.Linear(latent_dim, 12)

    def forward(self, features: torch.Tensor, num_frames: int) -> torch.Tensor:
        features = self.input_proj(features)
        B, D = features.shape

        queries = self.query_embed[:, :num_frames, :].expand(B, -1, -1)
        memory = features.unsqueeze(1).expand(-1, num_frames, -1)
        x = queries + memory

        x = self.transformer(x)
        trajectory = self.output_proj(x)
        return trajectory


class PhysicsSimulator:
    def __init__(self, gravity: float = 9.81, damping: float = 0.98):
        self.gravity = gravity
        self.damping = damping

    def simulate(
        self,
        positions: List[Tuple[float, float, float]],
        velocities: List[Tuple[float, float, float]],
    ) -> List[Tuple[float, float, float]]:
        n = len(positions)
        simulated = [positions[0]]

        pos = np.array(positions[0], dtype=np.float64)
        vel = np.array(velocities[0], dtype=np.float64)

        for i in range(1, n):
            vel[1] -= self.gravity * 0.01
            vel *= self.damping
            pos += vel * 0.01
            pos[1] = max(pos[1], 0.0)
            simulated.append((float(pos[0]), float(pos[1]), float(pos[2])))

        return simulated

    def apply_force(
        self,
        position: Tuple[float, float, float],
        velocity: Tuple[float, float, float],
        force: Tuple[float, float, float],
        mass: float = 1.0,
        dt: float = 0.01,
    ) -> Tuple:
        pos = np.array(position)
        vel = np.array(velocity)
        f = np.array(force)
        acc = f / mass
        vel += acc * dt
        pos += vel * dt
        return (float(pos[0]), float(pos[1]), float(pos[2])), (float(vel[0]), float(vel[1]), float(vel[2]))


class MotionSmoother:
    def __init__(self, window_size: int = 3):
        self.window_size = window_size

    def smooth(self, positions: List[Tuple[float, float, float]]) -> List[Tuple[float, float, float]]:
        if len(positions) < self.window_size:
            return positions

        smoothed = [positions[0]]
        for i in range(1, len(positions) - 1):
            half = self.window_size // 2
            start = max(0, i - half)
            end = min(len(positions), i + half + 1)
            window = positions[start:end]

            avg_x = sum(p[0] for p in window) / len(window)
            avg_y = sum(p[1] for p in window) / len(window)
            avg_z = sum(p[2] for p in window) / len(window)
            smoothed.append((avg_x, avg_y, avg_z))

        smoothed.append(positions[-1])
        return smoothed

    def smooth_trajectory(self, trajectory: np.ndarray) -> np.ndarray:
        kernel = np.ones(self.window_size) / self.window_size
        smoothed = np.apply_along_axis(
            lambda x: np.convolve(x, kernel, mode='same'), axis=0, arr=trajectory
        )
        return smoothed
