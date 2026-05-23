import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Optional, Tuple, List, Dict
from dataclasses import dataclass


@dataclass
class LightingConfig:
    type: str = "natural"
    intensity: float = 1.0
    temperature: float = 5500.0
    angle: Tuple[float, float] = (45.0, 30.0)
    softness: float = 0.5
    shadows_enabled: bool = True
    shadow_softness: float = 0.3
    volumetric_enabled: bool = False
    volumetric_intensity: float = 0.3
    volumetric_color: Tuple[float, float, float] = (1.0, 0.95, 0.9)
    ambient_light: float = 0.2
    specular_intensity: float = 0.5
    rim_light_enabled: bool = False
    rim_light_intensity: float = 0.3
    three_point_enabled: bool = False


@dataclass
class SkinConfig:
    subsurface_scattering: bool = True
    sss_strength: float = 0.3
    sss_radius: float = 5.0
    pore_detail: float = 0.5
    specular_roughness: float = 0.4
    oiliness: float = 0.2
    blush_enabled: bool = False
    blush_intensity: float = 0.1
    sweat_enabled: bool = False
    sweat_intensity: float = 0.3


@dataclass
class DepthOfFieldConfig:
    enabled: bool = False
    aperture: float = 2.8
    focal_length: float = 50.0
    focal_distance: float = 5.0
    blur_quality: str = "high"


class RenderingEnhancer:
    def __init__(self, device: str = "cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.lighting_model = VolumetricLightingModel().to(self.device)
        self.skin_enhancer = SkinEnhancementModel().to(self.device)
        self.shadow_model = ShadowGenerator().to(self.device)
        self.motion_blur_model = MotionBlurModel().to(self.device)
        self.dof_model = DepthOfFieldModel().to(self.device)
        self.color_grader = ColorGradingModel().to(self.device)

    def enhance_frame(
        self,
        frame: torch.Tensor,
        depth_map: Optional[torch.Tensor] = None,
        lighting: Optional[LightingConfig] = None,
        skin: Optional[SkinConfig] = None,
        dof: Optional[DepthOfFieldConfig] = None,
        motion_vectors: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        with torch.no_grad():
            x = frame.to(self.device)

            if lighting:
                x = self._apply_lighting(x, depth_map, lighting)

            if skin:
                x = self._enhance_skin(x, skin)

            if dof and dof.enabled and depth_map is not None:
                x = self.dof_model(x, depth_map, dof)

            if motion_vectors is not None:
                x = self.motion_blur_model(x, motion_vectors)

            return x

    def apply_volumetric_lighting(
        self,
        frame: torch.Tensor,
        light_position: Tuple[float, float],
        light_color: Tuple[float, float, float] = (1.0, 0.95, 0.8),
        intensity: float = 0.5,
        depth_map: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        with torch.no_grad():
            return self.lighting_model(frame.to(self.device), light_position, light_color, intensity, depth_map)

    def enhance_skin_texture(self, frame: torch.Tensor, face_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        with torch.no_grad():
            return self.skin_enhancer(frame.to(self.device), face_mask)

    def apply_shadows(
        self,
        frame: torch.Tensor,
        light_direction: Tuple[float, float, float],
        shadow_map: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        with torch.no_grad():
            return self.shadow_model(frame.to(self.device), light_direction, shadow_map)

    def apply_motion_blur(
        self,
        frames: torch.Tensor,
        motion_vectors: torch.Tensor,
    ) -> torch.Tensor:
        with torch.no_grad():
            return self.motion_blur_model(frames.to(self.device), motion_vectors.to(self.device))

    def apply_color_grading(
        self,
        frame: torch.Tensor,
        style: str = "cinematic",
        intensity: float = 1.0,
    ) -> torch.Tensor:
        with torch.no_grad():
            return self.color_grader(frame.to(self.device), style, intensity)

    def _apply_lighting(
        self,
        frame: torch.Tensor,
        depth_map: Optional[torch.Tensor],
        config: LightingConfig,
    ) -> torch.Tensor:
        x = frame

        if config.volumetric_enabled and depth_map is not None:
            pos = (config.angle[0] / 90.0, config.angle[1] / 90.0)
            x = self.lighting_model(x, pos, config.volumetric_color, config.volumetric_intensity, depth_map)

        if config.three_point_enabled:
            x = self._apply_three_point_lighting(x, config)

        return x

    def _apply_three_point_lighting(self, frame: torch.Tensor, config: LightingConfig) -> torch.Tensor:
        key_angle = config.angle[0]
        fill_angle = key_angle + 90
        rim_angle = key_angle + 180

        key_val = config.intensity * 0.7
        fill_val = config.intensity * 0.3
        rim_val = config.rim_light_intensity * 0.5 if config.rim_light_enabled else 0.0

        h, w = frame.shape[2:]
        y_coords = torch.linspace(-1, 1, h, device=frame.device).view(-1, 1).expand(-1, w)
        x_coords = torch.linspace(-1, 1, w, device=frame.device).view(1, -1).expand(h, -1)

        key_mask = torch.clamp((x_coords * np.cos(np.radians(key_angle)) + y_coords * np.sin(np.radians(key_angle))) * 0.5 + 0.5, 0, 1)
        fill_mask = torch.clamp((x_coords * np.cos(np.radians(fill_angle)) + y_coords * np.sin(np.radians(fill_angle))) * 0.5 + 0.5, 0, 1)
        rim_mask = torch.clamp((x_coords * np.cos(np.radians(rim_angle)) + y_coords * np.sin(np.radians(rim_angle))) * 0.5 + 0.5, 0, 1)

        mask = key_val * key_mask + fill_val * fill_mask + rim_val * rim_mask + config.ambient_light
        mask = mask.unsqueeze(0).unsqueeze(0)

        return frame * mask

    def setup_cinematic_lighting(self) -> LightingConfig:
        return LightingConfig(
            type="cinematic",
            intensity=1.2,
            temperature=4300.0,
            angle=(35.0, 25.0),
            softness=0.4,
            shadows_enabled=True,
            shadow_softness=0.2,
            volumetric_enabled=True,
            volumetric_intensity=0.4,
            volumetric_color=(1.0, 0.92, 0.85),
            ambient_light=0.15,
            three_point_enabled=True,
            specular_intensity=0.6,
            rim_light_enabled=True,
            rim_light_intensity=0.4,
        )

    def setup_luxury_lighting(self) -> LightingConfig:
        return LightingConfig(
            type="studio",
            intensity=1.5,
            temperature=5000.0,
            angle=(30.0, 20.0),
            softness=0.6,
            shadows_enabled=True,
            shadow_softness=0.4,
            volumetric_enabled=True,
            volumetric_intensity=0.3,
            volumetric_color=(1.0, 0.98, 0.95),
            ambient_light=0.1,
            three_point_enabled=True,
            specular_intensity=0.8,
            rim_light_enabled=True,
            rim_light_intensity=0.5,
        )

    def setup_dramatic_lighting(self) -> LightingConfig:
        return LightingConfig(
            type="dramatic",
            intensity=1.8,
            temperature=3200.0,
            angle=(60.0, 15.0),
            softness=0.2,
            shadows_enabled=True,
            shadow_softness=0.1,
            volumetric_enabled=True,
            volumetric_intensity=0.6,
            volumetric_color=(1.0, 0.85, 0.7),
            ambient_light=0.05,
            three_point_enabled=False,
            rim_light_enabled=True,
            rim_light_intensity=0.6,
        )

    def setup_product_lighting(self) -> LightingConfig:
        return LightingConfig(
            type="product",
            intensity=2.0,
            temperature=5500.0,
            angle=(45.0, 30.0),
            softness=0.8,
            shadows_enabled=True,
            shadow_softness=0.5,
            volumetric_enabled=False,
            ambient_light=0.2,
            three_point_enabled=True,
            specular_intensity=1.0,
            rim_light_enabled=True,
            rim_light_intensity=0.3,
        )


class VolumetricLightingModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(4, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.conv3 = nn.Conv2d(64, 32, 3, padding=1)
        self.conv4 = nn.Conv2d(32, 3, 3, padding=1)
        self.relu = nn.ReLU()

    def forward(
        self,
        frame: torch.Tensor,
        light_position: Tuple[float, float],
        light_color: Tuple[float, float, float],
        intensity: float,
        depth_map: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        B, C, H, W = frame.shape

        if depth_map is None:
            depth_map = torch.ones(B, 1, H, W, device=frame.device) * 0.5

        lx, ly = light_position
        grid_y, grid_x = torch.meshgrid(
            torch.linspace(-1, 1, H, device=frame.device),
            torch.linspace(-1, 1, W, device=frame.device),
            indexing='ij',
        )
        dist = torch.sqrt((grid_x - lx) ** 2 + (grid_y - ly) ** 2)
        light_attenuation = torch.exp(-dist * 3) * intensity

        volumetric = light_attenuation.unsqueeze(0).unsqueeze(0).expand(B, 3, -1, -1)
        color_tensor = torch.tensor(light_color, device=frame.device).view(1, 3, 1, 1)
        volumetric = volumetric * color_tensor

        x = torch.cat([frame, depth_map], dim=1)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        x = self.conv4(x)

        output = frame + volumetric * 0.5 + x * 0.3
        return torch.clamp(output, -1, 1)


class SkinEnhancementModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.conv3 = nn.Conv2d(64, 128, 3, padding=1)
        self.conv4 = nn.Conv2d(128, 64, 3, padding=1)
        self.conv5 = nn.Conv2d(64, 32, 3, padding=1)
        self.conv6 = nn.Conv2d(32, 3, 3, padding=1)
        self.relu = nn.ReLU()

        self.sss_conv = nn.Conv2d(3, 3, 15, padding=7, groups=3)

    def forward(self, frame: torch.Tensor, face_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        if face_mask is None:
            face_mask = torch.ones_like(frame[:, :1, :, :])

        sss = self.sss_conv(frame)
        blend = 0.3 * face_mask
        x = frame * (1 - blend) + sss * blend

        residual = self.relu(self.conv1(x))
        residual = self.relu(self.conv2(residual))
        residual = self.relu(self.conv3(residual))
        residual = self.relu(self.conv4(residual))
        residual = self.relu(self.conv5(residual))
        residual = self.conv6(residual)

        output = x + residual * 0.2
        return torch.clamp(output, -1, 1)


class ShadowGenerator(nn.Module):
    def __init__(self):
        super().__init__()
        self.shadow_net = nn.Sequential(
            nn.Conv2d(4, 32, 5, padding=2),
            nn.ReLU(),
            nn.Conv2d(32, 64, 5, padding=2),
            nn.ReLU(),
            nn.Conv2d(64, 32, 5, padding=2),
            nn.ReLU(),
            nn.Conv2d(32, 1, 5, padding=2),
            nn.Sigmoid(),
        )

    def forward(
        self,
        frame: torch.Tensor,
        light_direction: Tuple[float, float, float],
        shadow_map: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        B, C, H, W = frame.shape
        if shadow_map is None:
            shadow_map = torch.zeros(B, 1, H, W, device=frame.device)

        lx, ly, lz = light_direction
        angle = torch.atan2(ly, lx)
        grid_y, grid_x = torch.meshgrid(
            torch.linspace(-1, 1, H, device=frame.device),
            torch.linspace(-1, 1, W, device=frame.device),
            indexing='ij',
        )
        shadow_dir = grid_x * np.cos(angle.item()) + grid_y * np.sin(angle.item())
        shadow_dir = (shadow_dir * 0.5 + 0.5).unsqueeze(0).unsqueeze(0)

        x = torch.cat([frame, shadow_dir], dim=1)
        shadow_mask = self.shadow_net(x)
        shadow_mask = shadow_mask * 0.3

        output = frame * (1.0 - shadow_mask)
        return torch.clamp(output, -1, 1)


class MotionBlurModel(nn.Module):
    def __init__(self, max_kernel_size: int = 15):
        super().__init__()
        self.max_kernel_size = max_kernel_size

    def forward(self, frames: torch.Tensor, motion_vectors: torch.Tensor) -> torch.Tensor:
        B, C, H, W = frames.shape
        mv = motion_vectors
        mv_mag = torch.norm(mv, dim=1, keepdim=True)
        kernel_size = torch.clamp((mv_mag * self.max_kernel_size).int(), 3, self.max_kernel_size)

        blurred = torch.zeros_like(frames)
        for b in range(B):
            ks = kernel_size[b, 0, H // 2, W // 2].item()
            ks = int(ks) if ks % 2 == 1 else int(ks) + 1
            if ks > 1:
                kernel = torch.ones(1, 1, 1, ks, device=frames.device) / ks
                blurred[b:b+1] = F.conv2d(frames[b:b+1], kernel, padding=(0, ks // 2))
            else:
                blurred[b:b+1] = frames[b:b+1]

        return blurred


class DepthOfFieldModel(nn.Module):
    def __init__(self):
        super().__init__()

    def forward(self, frame: torch.Tensor, depth_map: torch.Tensor, config: DepthOfFieldConfig) -> torch.Tensor:
        coc = torch.abs(depth_map - config.focal_distance / 10.0) / config.aperture
        coc = torch.clamp(coc, 0, 1)

        max_blur = 15
        ks = int(max_blur * coc.mean().item())
        ks = ks if ks % 2 == 1 else ks + 1
        ks = max(1, min(ks, 31))

        if ks <= 1:
            return frame

        kernel = torch.ones(1, 1, 1, ks, device=frame.device) / ks
        blurred_h = F.conv2d(frame, kernel, padding=(0, ks // 2))
        kernel_v = torch.ones(1, 1, ks, 1, device=frame.device) / ks
        blurred = F.conv2d(blurred_h, kernel_v, padding=(ks // 2, 0))

        sharpness = 1.0 - coc
        output = frame * sharpness + blurred * (1 - sharpness)
        return output


class ColorGradingModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.luts = nn.ParameterDict({
            "cinematic": nn.Parameter(torch.randn(1, 3, 256)),
            "warm": nn.Parameter(torch.randn(1, 3, 256)),
            "cool": nn.Parameter(torch.randn(1, 3, 256)),
            "vintage": nn.Parameter(torch.randn(1, 3, 256)),
            "hdr": nn.Parameter(torch.randn(1, 3, 256)),
            "monochrome": nn.Parameter(torch.randn(1, 3, 256)),
            "teal_orange": nn.Parameter(torch.randn(1, 3, 256)),
            "bleach_bypass": nn.Parameter(torch.randn(1, 3, 256)),
        })

    def forward(self, frame: torch.Tensor, style: str = "cinematic", intensity: float = 1.0) -> torch.Tensor:
        if style == "hdr":
            return self._apply_hdr(frame, intensity)
        elif style == "monochrome":
            return self._apply_monochrome(frame, intensity)
        elif style == "teal_orange":
            return self._apply_teal_orange(frame, intensity)
        elif style == "warm":
            return self._apply_warm(frame, intensity)
        elif style == "cool":
            return self._apply_cool(frame, intensity)
        elif style == "vintage":
            return self._apply_vintage(frame, intensity)
        elif style == "bleach_bypass":
            return self._apply_bleach_bypass(frame, intensity)
        else:
            return self._apply_cinematic(frame, intensity)

    def _apply_cinematic(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        x = frame
        shadow_tint = torch.tensor([0.95, 0.92, 0.90], device=frame.device).view(1, 3, 1, 1)
        highlight_tint = torch.tensor([1.02, 1.01, 1.00], device=frame.device).view(1, 3, 1, 1)
        contrast = 1.15

        x = (x - 0.5) * contrast + 0.5
        x = torch.where(x < 0.5, x * shadow_tint, 1.0 - (1.0 - x) * highlight_tint)
        sat = 0.85
        gray = x.mean(dim=1, keepdim=True)
        x = gray + sat * (x - gray)

        return torch.lerp(frame, x, intensity)

    def _apply_teal_orange(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        x = frame
        shadows = torch.tensor([0.2, 0.5, 0.6], device=frame.device).view(1, 3, 1, 1)
        highlights = torch.tensor([1.0, 0.6, 0.2], device=frame.device).view(1, 3, 1, 1)
        luminance = x.mean(dim=1, keepdim=True)
        x = torch.lerp(shadows, highlights, luminance)
        return torch.lerp(frame, x, intensity)

    def _apply_warm(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        warm = torch.tensor([1.1, 0.95, 0.85], device=frame.device).view(1, 3, 1, 1)
        return torch.lerp(frame, frame * warm, intensity)

    def _apply_cool(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        cool = torch.tensor([0.85, 0.95, 1.1], device=frame.device).view(1, 3, 1, 1)
        return torch.lerp(frame, frame * cool, intensity)

    def _apply_vintage(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        x = frame
        x = (x - 0.5) * 0.9 + 0.5
        sepia = torch.tensor([0.9, 0.8, 0.6], device=frame.device).view(1, 3, 1, 1)
        x = x * sepia
        x = x + torch.randn_like(x) * 0.02
        return torch.lerp(frame, x, intensity)

    def _apply_hdr(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        x = frame
        shadows = torch.clamp((x - 0.05) / 0.95, 0, 1)
        midtones = torch.clamp((x - 0.2) / 0.6, 0, 1)
        highlights = torch.clamp((x - 0.8) / 0.2, 0, 1)
        x = shadows * 0.5 + midtones * 1.2 + highlights * 1.5
        x = torch.clamp(x, 0, 1)
        return torch.lerp(frame, x, intensity)

    def _apply_monochrome(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        gray = frame.mean(dim=1, keepdim=True).expand(-1, 3, -1, -1)
        return torch.lerp(frame, gray, intensity)

    def _apply_bleach_bypass(self, frame: torch.Tensor, intensity: float) -> torch.Tensor:
        x = frame
        contrast = 1.3
        x = (x - 0.5) * contrast + 0.5
        sat = 0.3
        gray = x.mean(dim=1, keepdim=True)
        x = gray + sat * (x - gray)
        x = torch.clamp(x, 0, 1)
        return torch.lerp(frame, x, intensity)
