import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field


@dataclass
class CameraPath:
    positions: List[Dict[str, float]] = field(default_factory=list)
    targets: List[Dict[str, float]] = field(default_factory=list)
    fovs: List[float] = field(default_factory=list)
    zooms: List[float] = field(default_factory=list)
    rolls: List[float] = field(default_factory=list)
    focuses: List[float] = field(default_factory=list)


@dataclass
class CameraPreset:
    name: str
    movement_type: str
    description: str
    default_params: Dict[str, Any]


class CameraControlModel:
    def __init__(self, num_frames: int = 32):
        self.num_frames = num_frames
        self.presets = self._init_presets()
        self.position_smoother = CameraPositionSmoother()

    def _init_presets(self) -> Dict[str, CameraPreset]:
        return {
            "static": CameraPreset(
                name="Static Shot",
                movement_type="static",
                description="Fixed camera position, no movement",
                default_params={"position": {"x": 0, "y": 0, "z": 5}},
            ),
            "dolly_in": CameraPreset(
                name="Dolly In",
                movement_type="dolly",
                description="Camera moves towards subject",
                default_params={"start_z": 10, "end_z": 2, "y": 0, "x": 0},
            ),
            "dolly_out": CameraPreset(
                name="Dolly Out",
                movement_type="dolly",
                description="Camera moves away from subject",
                default_params={"start_z": 2, "end_z": 10, "y": 0, "x": 0},
            ),
            "track_left": CameraPreset(
                name="Track Left",
                movement_type="track",
                description="Camera moves to the left",
                default_params={"start_x": 5, "end_x": -5, "z": 5, "y": 0},
            ),
            "track_right": CameraPreset(
                name="Track Right",
                movement_type="track",
                description="Camera moves to the right",
                default_params={"start_x": -5, "end_x": 5, "z": 5, "y": 0},
            ),
            "pan_left": CameraPreset(
                name="Pan Left",
                movement_type="pan",
                description="Camera rotates left, position stays",
                default_params={"target_start_x": 5, "target_end_x": -5},
            ),
            "pan_right": CameraPreset(
                name="Pan Right",
                movement_type="pan",
                description="Camera rotates right, position stays",
                default_params={"target_start_x": -5, "target_end_x": 5},
            ),
            "tilt_up": CameraPreset(
                name="Tilt Up",
                movement_type="tilt",
                description="Camera tilts upward",
                default_params={"target_start_y": 0, "target_end_y": 5},
            ),
            "tilt_down": CameraPreset(
                name="Tilt Down",
                movement_type="tilt",
                description="Camera tilts downward",
                default_params={"target_start_y": 0, "target_end_y": -5},
            ),
            "crane_up": CameraPreset(
                name="Crane Up",
                movement_type="crane",
                description="Camera rises upward",
                default_params={"start_y": -2, "end_y": 5, "z": 5},
            ),
            "crane_down": CameraPreset(
                name="Crane Down",
                movement_type="crane",
                description="Camera descends downward",
                default_params={"start_y": 5, "end_y": -2, "z": 5},
            ),
            "orbit": CameraPreset(
                name="Orbit",
                movement_type="orbit",
                description="Camera orbits around subject",
                default_params={"radius": 5, "start_angle": 0, "end_angle": 360, "height": 0},
            ),
            "handheld": CameraPreset(
                name="Handheld",
                movement_type="handheld",
                description="Simulates handheld camera shake",
                default_params={"intensity": 0.05, "base_z": 5},
            ),
            "dolly_zoom": CameraPreset(
                name="Dolly Zoom",
                movement_type="dolly_zoom",
                description="Dolly + zoom to create vertigo effect",
                default_params={"start_z": 10, "end_z": 3, "start_fov": 20, "end_fov": 70},
            ),
            "aerial": CameraPreset(
                name="Aerial Shot",
                movement_type="aerial",
                description="Bird's eye view, descending",
                default_params={"start_height": 50, "end_height": 10, "x": 0, "z": 0},
            ),
        }

    def generate_camera_path(
        self,
        preset_name: str = "static",
        custom_params: Optional[Dict[str, Any]] = None,
        num_frames: Optional[int] = None,
    ) -> CameraPath:
        n = num_frames or self.num_frames
        preset = self.presets.get(preset_name)
        if preset is None:
            preset = self.presets["static"]

        params = dict(preset.default_params)
        if custom_params:
            params.update(custom_params)

        path = CameraPath()

        for i in range(n):
            t = i / max(n - 1, 1)

            if preset.movement_type == "static":
                pos = {"x": params["position"]["x"], "y": params["position"]["y"], "z": params["position"]["z"]}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "dolly":
                z = params["start_z"] + (params["end_z"] - params["start_z"]) * t
                pos = {"x": params["x"], "y": params["y"], "z": z}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "track":
                x = params["start_x"] + (params["end_x"] - params["start_x"]) * t
                pos = {"x": x, "y": params["y"], "z": params["z"]}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "pan":
                target_x = params["target_start_x"] + (params["target_end_x"] - params["target_start_x"]) * t
                pos = {"x": 0, "y": 0, "z": 5}
                target = {"x": target_x, "y": 0, "z": 0}

            elif preset.movement_type == "tilt":
                target_y = params["target_start_y"] + (params["target_end_y"] - params["target_start_y"]) * t
                pos = {"x": 0, "y": 0, "z": 5}
                target = {"x": 0, "y": target_y, "z": 0}

            elif preset.movement_type == "crane":
                y = params["start_y"] + (params["end_y"] - params["start_y"]) * t
                pos = {"x": 0, "y": y, "z": params["z"]}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "orbit":
                angle = params["start_angle"] + (params["end_angle"] - params["start_angle"]) * t
                angle_rad = np.radians(angle)
                x = params["radius"] * np.cos(angle_rad)
                z = params["radius"] * np.sin(angle_rad)
                pos = {"x": float(x), "y": params["height"], "z": float(z)}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "handheld":
                intensity = params["intensity"]
                shake_x = intensity * np.sin(2 * np.pi * 3 * t + np.random.uniform(0, 2 * np.pi))
                shake_y = intensity * np.sin(2 * np.pi * 2.7 * t + np.random.uniform(0, 2 * np.pi))
                shake_z = intensity * 0.5 * np.sin(2 * np.pi * 4 * t + np.random.uniform(0, 2 * np.pi))
                pos = {"x": 0 + shake_x, "y": 0 + shake_y, "z": params["base_z"] + shake_z}
                target = {"x": 0, "y": 0, "z": 0}

            elif preset.movement_type == "dolly_zoom":
                z = params["start_z"] + (params["end_z"] - params["start_z"]) * t
                fov = params["start_fov"] + (params["end_fov"] - params["start_fov"]) * t
                pos = {"x": 0, "y": 0, "z": z}
                target = {"x": 0, "y": 0, "z": 0}
                path.fovs.append(float(fov))

            elif preset.movement_type == "aerial":
                height = params["start_height"] + (params["end_height"] - params["start_height"]) * t
                pos = {"x": params["x"], "y": height, "z": params["z"]}
                target = {"x": 0, "y": -height * 0.5, "z": 0}

            else:
                pos = {"x": 0, "y": 0, "z": 5}
                target = {"x": 0, "y": 0, "z": 0}

            path.positions.append(pos)
            path.targets.append(target)
            path.fovs.append(45.0)
            path.zooms.append(1.0)
            path.rolls.append(0.0)
            path.focuses.append(5.0)

        return path

    def apply_camera_movement(
        self,
        frames: torch.Tensor,
        camera_path: CameraPath,
    ) -> torch.Tensor:
        return frames

    def get_preset_list(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": name,
                "movement_type": preset.movement_type,
                "description": preset.description,
            }
            for name, preset in self.presets.items()
        ]

    def create_custom_path(
        self,
        keyframes: List[Dict[str, Any]],
        num_frames: int,
    ) -> CameraPath:
        path = CameraPath()
        for i in range(num_frames):
            t = i / max(num_frames - 1, 1)
            interp_pos = self._interpolate_keyframes(keyframes, t, "position")
            interp_target = self._interpolate_keyframes(keyframes, t, "target")
            path.positions.append(interp_pos)
            path.targets.append(interp_target)
            path.fovs.append(45.0)
            path.zooms.append(1.0)
            path.rolls.append(0.0)
            path.focuses.append(5.0)
        return path

    def _interpolate_keyframes(
        self, keyframes: List[Dict], t: float, key: str
    ) -> Dict[str, float]:
        if len(keyframes) == 0:
            return {"x": 0, "y": 0, "z": 0}

        positions = [kf[key] for kf in keyframes if key in kf]
        if not positions:
            return {"x": 0, "y": 0, "z": 0}

        if len(positions) == 1:
            return positions[0]

        idx = t * (len(positions) - 1)
        idx0 = int(np.floor(idx))
        idx1 = min(idx0 + 1, len(positions) - 1)
        frac = idx - idx0

        p0 = positions[idx0]
        p1 = positions[idx1]

        return {
            "x": p0["x"] + (p1["x"] - p0["x"]) * frac,
            "y": p0["y"] + (p1["y"] - p0["y"]) * frac,
            "z": p0["z"] + (p1["z"] - p0["z"]) * frac,
        }


class CameraPositionSmoother:
    def __init__(self, window_size: int = 5):
        self.window_size = window_size

    def smooth_path(self, path: CameraPath) -> CameraPath:
        smoothed = CameraPath()

        for i in range(len(path.positions)):
            half = self.window_size // 2
            start = max(0, i - half)
            end = min(len(path.positions), i + half + 1)
            window = path.positions[start:end]

            avg_x = sum(p["x"] for p in window) / len(window)
            avg_y = sum(p["y"] for p in window) / len(window)
            avg_z = sum(p["z"] for p in window) / len(window)

            smoothed.positions.append({"x": avg_x, "y": avg_y, "z": avg_z})

        smoothed.targets = path.targets
        smoothed.fovs = path.fovs
        smoothed.zooms = path.zooms
        smoothed.rolls = path.rolls
        smoothed.focuses = path.focuses

        return smoothed
