import numpy as np
from typing import Optional, Tuple, List, Dict
from dataclasses import dataclass
from enum import Enum


class HighlightType(Enum):
    GLOW = "glow"
    SPARKLE = "sparkle"
    ROTATE = "rotate"
    ZOOM = "zoom"
    OUTLINE = "outline"
    LIGHT_BURST = "light_burst"
    FLOATING = "floating"
    LENS_FLARE = "lens_flare"


@dataclass
class ProductHighlightConfig:
    enabled: bool = True
    highlight_type: HighlightType = HighlightType.GLOW
    glow_color: Tuple[int, int, int] = (255, 215, 0)
    glow_intensity: float = 0.6
    glow_radius: int = 30
    sparkle_count: int = 20
    sparkle_speed: float = 1.0
    rotation_speed: float = 30.0
    zoom_amount: float = 1.2
    border_color: Tuple[int, int, int] = (255, 255, 255)
    border_width: int = 3
    light_burst_color: Tuple[int, int, int] = (255, 255, 200)
    float_amplitude: float = 5.0
    float_speed: float = 1.5
    duration: float = 3.0
    fade_in: float = 0.3
    fade_out: float = 0.5


class ProductHighlightEngine:
    def __init__(self):
        self.config = ProductHighlightConfig()

    def apply_product_highlight(
        self,
        frame: np.ndarray,
        center_x: Optional[int] = None,
        center_y: Optional[int] = None,
        radius: int = 50,
        time: float = 0.0,
        highlight_type: Optional[HighlightType] = None,
    ) -> np.ndarray:
        h, w = frame.shape[:2]
        if center_x is None:
            center_x = w // 2
        if center_y is None:
            center_y = h // 2

        t = highlight_type or self.config.highlight_type

        if t == HighlightType.GLOW:
            return self._apply_glow(frame, center_x, center_y, radius, time)
        elif t == HighlightType.SPARKLE:
            return self._apply_sparkle(frame, center_x, center_y, radius, time)
        elif t == HighlightType.OUTLINE:
            return self._apply_outline(frame, center_x, center_y, radius, time)
        elif t == HighlightType.LIGHT_BURST:
            return self._apply_light_burst(frame, center_x, center_y, radius, time)
        elif t == HighlightType.FLOATING:
            return self._apply_floating(frame, center_x, center_y, radius, time)
        elif t == HighlightType.LENS_FLARE:
            return self._apply_lens_flare(frame, center_x, center_y, radius, time)
        elif t == HighlightType.ROTATE:
            return self._apply_rotation_glow(frame, center_x, center_y, radius, time)
        else:
            return self._apply_glow(frame, center_x, center_y, radius, time)

    def _apply_glow(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - cx)**2 + (Y - cy)**2)

        glow_strength = self.config.glow_intensity
        if time < self.config.fade_in:
            glow_strength *= time / self.config.fade_in
        elif time > self.config.duration - self.config.fade_out:
            remaining = self.config.duration - time
            glow_strength *= max(0, remaining / self.config.fade_out)

        glow_mask = np.exp(-dist / (radius * 0.5))
        glow_mask = np.clip(glow_mask * glow_strength, 0, 1)
        glow_mask_3d = np.stack([glow_mask] * 3, axis=-1)

        glow_color = np.array(self.config.glow_color, dtype=np.float32) / 255.0
        for c in range(3):
            result[:, :, c] = np.clip(
                result[:, :, c].astype(np.float32) * (1 - glow_mask * 0.2) +
                glow_mask * glow_color[c] * 255 * glow_strength,
                0, 255
            ).astype(np.uint8)

        return result

    def _apply_sparkle(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]

        np.random.seed(int(time * 10))
        for _ in range(self.config.sparkle_count):
            angle = np.random.uniform(0, 2 * np.pi)
            r = np.random.uniform(0, radius)
            sx = int(cx + r * np.cos(angle))
            sy = int(cy + r * np.sin(angle))

            if 0 <= sx < w and 0 <= sy < h:
                sparkle_phase = (time * self.config.sparkle_speed + np.random.uniform(0, 2 * np.pi)) % (2 * np.pi)
                sparkle_intensity = max(0, np.sin(sparkle_phase))

                if sparkle_intensity > 0.3:
                    size = max(1, int(sparkle_intensity * 3))
                    for dx in range(-size, size + 1):
                        for dy in range(-size, size + 1):
                            dist = np.sqrt(dx**2 + dy**2)
                            if dist <= size:
                                px, py = sx + dx, sy + dy
                                if 0 <= px < w and 0 <= py < h:
                                    brightness = (1 - dist / size) * sparkle_intensity * 0.8
                                    result[py, px, 0] = np.clip(result[py, px, 0] + brightness * 255, 0, 255).astype(np.uint8)
                                    result[py, px, 1] = np.clip(result[py, px, 1] + brightness * 255, 0, 255).astype(np.uint8)
                                    result[py, px, 2] = np.clip(result[py, px, 2] + brightness * 200, 0, 255).astype(np.uint8)

        return result

    def _apply_outline(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - cx)**2 + (Y - cy)**2)

        pulse = 0.5 + 0.5 * np.sin(time * 4)
        inner = radius - self.config.border_width
        outer = radius + self.config.border_width
        edge_mask = np.clip((dist - inner) / max(outer - inner, 1), 0, 1) * np.clip((outer - dist) / max(outer - inner, 1), 0, 1)
        edge_mask *= pulse * 0.8

        for c in range(3):
            result[:, :, c] = np.clip(
                result[:, :, c].astype(np.float32) + edge_mask * self.config.border_color[c] * 0.5,
                0, 255
            ).astype(np.uint8)

        return result

    def _apply_light_burst(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        dx, dy = X - cx, Y - cy
        dist = np.sqrt(dx**2 + dy**2) + 1
        angle = np.arctan2(dy, dx)

        burst_intensity = 0.5 + 0.5 * np.sin(time * 3)
        rays = np.abs(np.cos(angle * 4 + time * 2)) * burst_intensity
        burst = np.exp(-dist / (radius * 0.3)) * rays
        burst = np.clip(burst, 0, 1)

        burst_color = np.array(self.config.light_burst_color, dtype=np.float32) / 255.0
        for c in range(3):
            result[:, :, c] = np.clip(
                result[:, :, c].astype(np.float32) + burst * burst_color[c] * 255 * 0.6,
                0, 255
            ).astype(np.uint8)

        return result

    def _apply_floating(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        from PIL import Image
        pil_img = Image.fromarray(result)

        float_offset = self.config.float_amplitude * np.sin(time * self.config.float_speed)

        shadow_y = cy + int(float_offset) + radius + 10
        shadow_alpha = max(0, 0.3 - abs(float_offset) / (radius * 2))
        if 0 <= shadow_y < frame.shape[0]:
            shadow_size = radius // 2
            Y, X = np.ogrid[:frame.shape[0], :frame.shape[1]]
            shadow_dist = np.sqrt((X - cx)**2 + (Y - shadow_y)**2)
            shadow_mask = np.exp(-shadow_dist / (shadow_size * 0.5)) * shadow_alpha * 0.3
            for c in range(3):
                result[:, :, c] = np.clip(
                    result[:, :, c].astype(np.float32) * (1 - shadow_mask), 0, 255
                ).astype(np.uint8)

        new_cy = cy + int(float_offset)
        if 0 <= new_cy < frame.shape[0]:
            Y, X = np.ogrid[:frame.shape[0], :frame.shape[1]]
            dist = np.sqrt((X - cx)**2 + (Y - new_cy)**2)
            glow_mask = np.exp(-dist / (radius * 0.4)) * 0.3
            for c in range(3):
                result[:, :, c] = np.clip(
                    result[:, :, c].astype(np.float32) + glow_mask * 255 * 0.15,
                    0, 255
                ).astype(np.uint8)

        return result

    def _apply_lens_flare(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        dx, dy = X - cx, Y - cy
        dist = np.sqrt(dx**2 + dy**2)
        angle = np.arctan2(dy, dx)

        flare_dir = np.array([np.cos(time * 0.5), np.sin(time * 0.5)])
        flare_proj = (dx * flare_dir[0] + dy * flare_dir[1]) / max(w, h)
        flare = np.exp(-np.abs(flare_proj) * 5) * np.exp(-dist / (w * 0.5))
        flare = np.clip(flare * 0.4, 0, 1)

        result[:, :, 0] = np.clip(result[:, :, 0].astype(np.float32) + flare * 255 * 0.5, 0, 255).astype(np.uint8)
        result[:, :, 1] = np.clip(result[:, :, 1].astype(np.float32) + flare * 255 * 0.3, 0, 255).astype(np.uint8)
        result[:, :, 2] = np.clip(result[:, :, 2].astype(np.float32) + flare * 255 * 0.1, 0, 255).astype(np.uint8)

        return result

    def _apply_rotation_glow(
        self, frame: np.ndarray, cx: int, cy: int, radius: int, time: float
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        dx, dy = X - cx, Y - cy
        dist = np.sqrt(dx**2 + dy**2)
        angle = np.arctan2(dy, dx) + time * self.config.rotation_speed * np.pi / 180

        rotary_glow = np.abs(np.sin(angle * 3)) * np.exp(-dist / (radius * 0.8))
        rotary_glow = np.clip(rotary_glow * 0.5, 0, 1)

        glow_color = np.array(self.config.glow_color, dtype=np.float32) / 255.0
        for c in range(3):
            result[:, :, c] = np.clip(
                result[:, :, c].astype(np.float32) + rotary_glow * glow_color[c] * 255 * 0.6,
                0, 255
            ).astype(np.uint8)

        return result

    def set_config(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
