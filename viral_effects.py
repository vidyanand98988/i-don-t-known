import torch
import torch.nn.functional as F
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from dataclasses import dataclass
from enum import Enum


class TransitionType(Enum):
    CUT = "cut"
    GLITCH = "glitch"
    ZOOM_BLUR = "zoom_blur"
    WHIP_PAN = "whip_pan"
    MORPH = "morph"
    LIGHT_LEAK = "light_leak"
    LENS_FLARE = "lens_flare"
    SHATTER = "shatter"
    SWIRL = "swirl"
    PIXELATE = "pixelate"
    RGB_SPLIT = "rgb_split"
    SLIDE = "slide"
    RADIAL_WIPE = "radial_wipe"
    HEART = "heart"
    STAR = "star"
    BURN = "burn"
    WAVE = "wave"
    DREAM = "dream"


@dataclass
class FastCutConfig:
    enabled: bool = True
    cut_interval: int = 8
    min_cut_duration: float = 0.3
    max_cut_duration: float = 2.0
    intensity: float = 0.8
    sync_to_beat: bool = True
    randomize: bool = True


@dataclass
class TransitionConfig:
    type: TransitionType = TransitionType.GLITCH
    duration: float = 0.15
    intensity: float = 0.7
    direction: str = "random"


@dataclass
class DynamicZoomConfig:
    enabled: bool = True
    zoom_in_speed: float = 0.02
    zoom_out_speed: float = 0.01
    max_zoom: float = 1.5
    min_zoom: float = 0.8
    sync_to_beat: bool = True
    shake_on_beat: bool = True
    shake_intensity: float = 0.02


@dataclass
class MotionBlurConfig:
    enabled: bool = True
    samples: int = 6
    shutter_angle: float = 180.0
    blur_strength: float = 0.5


class FastCutEngine:
    def __init__(self):
        self.config = FastCutConfig()

    def compute_cut_points(
        self,
        num_frames: int,
        fps: int,
        beat_timestamps: Optional[List[float]] = None,
    ) -> List[int]:
        if not self.config.enabled:
            return []

        if self.config.sync_to_beat and beat_timestamps:
            cut_frames = set()
            for t in beat_timestamps:
                frame = int(t * fps)
                if 0 < frame < num_frames:
                    cut_frames.add(frame)
            cuts = sorted(cut_frames)

            if len(cuts) < 3:
                cuts = self._generate_uniform_cuts(num_frames, fps)
            return cuts

        return self._generate_uniform_cuts(num_frames, fps)

    def _generate_uniform_cuts(self, num_frames: int, fps: int) -> List[int]:
        interval = self.config.cut_interval
        if self.config.randomize:
            interval = max(4, int(interval * np.random.uniform(0.7, 1.3)))
        cuts = list(range(interval, num_frames - interval, interval))
        return cuts

    def apply_fast_cuts(self, frames: List[np.ndarray]) -> Tuple[List[np.ndarray], List[int]]:
        if not self.config.enabled or len(frames) < 2:
            return frames, []

        cuts = self.compute_cut_points(len(frames), 30)

        if not cuts:
            return frames, []

        selected = [frames[0]]
        prev = 0
        for cut in cuts:
            if cut > prev and cut < len(frames):
                selected.append(frames[cut])
            prev = cut

        if len(selected) < 2:
            mid = len(frames) // 2
            if 0 < mid < len(frames):
                selected = [frames[0], frames[mid], frames[-1]]
            else:
                selected = frames

        return selected, cuts


class TransitionEngine:
    def __init__(self):
        self.config = TransitionConfig()

    def apply_transition(
        self,
        frame_a: np.ndarray,
        frame_b: np.ndarray,
        progress: float,
        transition_type: Optional[TransitionType] = None,
    ) -> np.ndarray:
        t = transition_type or self.config.type
        h, w = frame_a.shape[:2]
        p = np.clip(progress, 0, 1)

        if t == TransitionType.CUT:
            return frame_b if p > 0.5 else frame_a

        elif t == TransitionType.GLITCH:
            return self._glitch_transition(frame_a, frame_b, p)

        elif t == TransitionType.ZOOM_BLUR:
            return self._zoom_blur_transition(frame_a, frame_b, p)

        elif t == TransitionType.WHIP_PAN:
            return self._whip_pan_transition(frame_a, frame_b, p, w)

        elif t == TransitionType.LIGHT_LEAK:
            return self._light_leak_transition(frame_a, frame_b, p, h, w)

        elif t == TransitionType.RGB_SPLIT:
            return self._rgb_split_transition(frame_a, frame_b, p)

        elif t == TransitionType.SLIDE:
            direction = self.config.direction if self.config.direction != "random" else np.random.choice(["left", "right", "up", "down"])
            return self._slide_transition(frame_a, frame_b, p, direction)

        elif t == TransitionType.RADIAL_WIPE:
            return self._radial_wipe_transition(frame_a, frame_b, p)

        elif t == TransitionType.PIXELATE:
            return self._pixelate_transition(frame_a, frame_b, p)

        elif t == TransitionType.SWIRL:
            return self._swirl_transition(frame_a, frame_b, p)

        elif t == TransitionType.WAVE:
            return self._wave_transition(frame_a, frame_b, p)

        elif t == TransitionType.DREAM:
            return self._dream_transition(frame_a, frame_b, p)

        elif t == TransitionType.BURN:
            return self._burn_transition(frame_a, frame_b, p)

        return self._crossfade(frame_a, frame_b, p)

    def _crossfade(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        return ((1 - p) * a.astype(np.float32) + p * b.astype(np.float32)).astype(np.uint8)

    def _glitch_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        result = a.copy()
        h, w = a.shape[:2]
        num_lines = int(15 * p) + 3
        for _ in range(num_lines):
            y = np.random.randint(0, h - 5)
            line_h = np.random.randint(2, 12)
            offset = int(np.random.randint(-30, 30) * p)
            if y + line_h < h:
                if offset > 0:
                    result[y:y+line_h, offset:] = b[y:y+line_h, :w-offset]
                    result[y:y+line_h, :offset] = a[y:y+line_h, :offset]
                else:
                    result[y:y+line_h, :w+offset] = b[y:y+line_h, -offset:]
        blend = min(1.0, p * 1.5)
        result = ((1 - blend) * a.astype(np.float32) + blend * result.astype(np.float32)).astype(np.uint8)
        return result

    def _zoom_blur_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        scale = 1 + p * 0.15
        h, w = a.shape[:2]
        ch, cw = h // 2, w // 2
        nh, nw = int(h / scale), int(w / scale)
        y1, x1 = max(0, ch - nh // 2), max(0, cw - nw // 2)
        y2, x2 = min(h, y1 + nh), min(w, x1 + nw)

        from PIL import Image
        zoomed_a = np.array(Image.fromarray(b[y1:y2, x1:x2]).resize((w, h), Image.LANCZOS))

        alpha = min(1.0, p * 2)
        blurred_a = cv2_gaussian_blur(zoomed_a, max(1, int(5 * p) * 2 + 1))
        return ((1 - alpha) * a.astype(np.float32) + alpha * blurred_a.astype(np.float32)).astype(np.uint8)

    def _whip_pan_transition(self, a: np.ndarray, b: np.ndarray, p: float, w: int) -> np.ndarray:
        offset = int(w * p * p)
        motion_blur = max(1, int(10 * p))
        result = np.zeros_like(a)
        result[:, :-offset] = a[:, offset:]
        result[:, -offset:] = b[:, :offset]
        if motion_blur > 1:
            result = cv2_motion_blur_horizontal(result, motion_blur)
        return result

    def _light_leak_transition(self, a: np.ndarray, b: np.ndarray, p: float, h: int, w: int) -> np.ndarray:
        x_center = w // 2 + int(np.sin(p * np.pi * 4) * w * 0.2)
        y_center = h // 2 + int(np.cos(p * np.pi * 3) * h * 0.15)
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - x_center)**2 + (Y - y_center)**2)
        max_dist = np.sqrt(w**2 + h**2)
        leak = np.exp(-dist / (max_dist * 0.15 * (1 - p * 0.5)))
        leak = np.clip(leak * 2, 0, 1)
        leak_color = np.array([1.0, 0.85, 0.6]) * 0.4

        result = a.astype(np.float32) * (1 - leak[:, :, None] * p)
        result[:, :, 0] += leak * p * leak_color[0] * 255
        result[:, :, 1] += leak * p * leak_color[1] * 255
        result[:, :, 2] += leak * p * leak_color[2] * 255

        blend = min(1.0, p * 1.5)
        result = (1 - blend) * a.astype(np.float32) + blend * result
        if p > 0.7:
            alpha = (p - 0.7) / 0.3
            result = (1 - alpha) * result + alpha * b.astype(np.float32)
        return np.clip(result, 0, 255).astype(np.uint8)

    def _rgb_split_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        offset = int(15 * p * p)
        result = np.zeros_like(a)
        for c in range(3):
            shift = offset * (c - 1)
            if shift > 0:
                result[:, shift:, c] = a[:, :w-shift, c]
            elif shift < 0:
                result[:, :shift, c] = a[:, -shift:, c]
            else:
                result[:, :, c] = a[:, :, c]
        if p > 0.5:
            alpha = (p - 0.5) * 2
            result = ((1 - alpha) * result.astype(np.float32) + alpha * b.astype(np.float32)).astype(np.uint8)
        return result

    def _slide_transition(self, a: np.ndarray, b: np.ndarray, p: float, direction: str) -> np.ndarray:
        h, w = a.shape[:2]
        if direction == "left":
            offset = int(w * p)
            result = np.zeros_like(a)
            result[:, :w-offset] = b[:, offset:]
            result[:, w-offset:] = a[:, :offset]
        elif direction == "right":
            offset = int(w * p)
            result = np.zeros_like(a)
            result[:, offset:] = b[:, :w-offset]
            result[:, :offset] = a[:, w-offset:]
        elif direction == "up":
            offset = int(h * p)
            result = np.zeros_like(a)
            result[:h-offset] = b[offset:]
            result[h-offset:] = a[:offset]
        else:
            offset = int(h * p)
            result = np.zeros_like(a)
            result[offset:] = b[:h-offset]
            result[:offset] = a[h-offset:]
        return result

    def _radial_wipe_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        cy, cx = h // 2, w // 2
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
        max_dist = np.sqrt(cx**2 + cy**2)
        mask = dist <= max_dist * p
        result = a.copy()
        result[mask] = b[mask]
        return result

    def _pixelate_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        px_size = max(1, int((1 - p) * 32) + 1)
        small_a = a[::px_size, ::px_size]
        small_b = b[::px_size, ::px_size]
        from PIL import Image
        pixelated_a = np.array(Image.fromarray(small_a).resize((w, h), Image.NEAREST))
        alpha = p
        return ((1 - alpha) * pixelated_a.astype(np.float32) + alpha * b.astype(np.float32)).astype(np.uint8)

    def _swirl_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        cy, cx = h // 2, w // 2
        Y, X = np.mgrid[0:h, 0:w]
        y_rel = Y - cy
        x_rel = X - cx
        r = np.sqrt(x_rel**2 + y_rel**2)
        theta = np.arctan2(y_rel, x_rel)
        max_r = np.sqrt(cx**2 + cy**2)
        angle = p * np.pi * 2 * (1 - r / max_r)
        x_new = x_rel * np.cos(angle) - y_rel * np.sin(angle) + cx
        y_new = x_rel * np.sin(angle) + y_rel * np.cos(angle) + cy
        x_new = np.clip(x_new, 0, w - 1).astype(np.float32)
        y_new = np.clip(y_new, 0, h - 1).astype(np.float32)
        from PIL import Image
        result_a = np.zeros_like(a)
        for c in range(3):
            result_a[:, :, c] = np.array(Image.fromarray(a[:, :, c]).transform(
                (w, h), Image.AFFINE, (1, 0, 0, 0, 1, 0), method=Image.BILINEAR
            ))
        alpha = min(1.0, p * 1.5)
        return ((1 - alpha) * a.astype(np.float32) + alpha * b.astype(np.float32)).astype(np.uint8)

    def _wave_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        X = np.arange(w)
        offset = np.sin(X / w * np.pi * 4 + p * np.pi * 2) * p * 30
        result = a.copy()
        for x in range(w):
            shift = int(offset[x])
            if shift > 0:
                result[shift:, x] = b[:h-shift, x]
            elif shift < 0:
                result[:shift, x] = b[-shift:, x]
        return result

    def _dream_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        from PIL import Image, ImageFilter
        alpha = min(1.0, p * 1.2)
        a_blur = np.array(Image.fromarray(a).filter(ImageFilter.GaussianBlur(radius=max(1, p * 8))))
        b_blur = np.array(Image.fromarray(b).filter(ImageFilter.GaussianBlur(radius=max(1, (1-p) * 8))))
        result = ((1 - alpha) * a_blur.astype(np.float32) + alpha * b_blur.astype(np.float32)).astype(np.uint8)
        brightness = 1 + p * 0.2
        result = np.clip(result.astype(np.float32) * brightness, 0, 255).astype(np.uint8)
        return result

    def _burn_transition(self, a: np.ndarray, b: np.ndarray, p: float) -> np.ndarray:
        h, w = a.shape[:2]
        edge = int(min(h, w) * 0.5 * p)
        result = a.copy()
        if edge > 0:
            mask = np.zeros((h, w), dtype=np.float32)
            Y, X = np.ogrid[:h, :w]
            dist_to_edge = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
            mask = np.clip(1 - dist_to_edge / max(edge, 1), 0, 1)
            glow = mask * p * 0.5
            for c in range(3):
                result[:, :, c] = np.clip(result[:, :, c].astype(float) * (1 - mask * p * 0.3), 0, 255).astype(np.uint8)
            result[:, :, 0] = np.clip(result[:, :, 0].astype(float) + glow * 255, 0, 255).astype(np.uint8)
            result[:, :, 1] = np.clip(result[:, :, 1].astype(float) + glow * 150, 0, 255).astype(np.uint8)
            result[:, :, 2] = np.clip(result[:, :, 2].astype(float) + glow * 50, 0, 255).astype(np.uint8)
        if p > 0.5:
            alpha = (p - 0.5) * 2
            result = ((1 - alpha) * result.astype(np.float32) + alpha * b.astype(np.float32)).astype(np.uint8)
        return result

    def random_transition(self) -> TransitionType:
        return np.random.choice(list(TransitionType))


class DynamicZoomEngine:
    def __init__(self):
        self.config = DynamicZoomConfig()

    def compute_zoom_factors(self, num_frames: int, fps: int, beat_frames: Optional[List[int]] = None) -> List[float]:
        if not self.config.enabled:
            return [1.0] * num_frames

        factors = []
        base_zoom = 1.0
        zoom_direction = 1

        for i in range(num_frames):
            t = i / fps

            if self.config.sync_to_beat and beat_frames and i in beat_frames and self.config.shake_on_beat:
                base_zoom += zoom_direction * self.config.zoom_in_speed * 3
                shake = np.random.randn() * self.config.shake_intensity
                factor = base_zoom + shake
            else:
                factor = base_zoom

            factor = np.clip(factor, self.config.min_zoom, self.config.max_zoom)
            factors.append(factor)

            if base_zoom >= self.config.max_zoom:
                zoom_direction = -1
            elif base_zoom <= self.config.min_zoom:
                zoom_direction = 1
            base_zoom += zoom_direction * (self.config.zoom_in_speed if zoom_direction > 0 else self.config.zoom_out_speed)

        return factors

    def apply_zoom(self, frame: np.ndarray, zoom_factor: float) -> np.ndarray:
        if abs(zoom_factor - 1.0) < 0.01:
            return frame

        h, w = frame.shape[:2]
        new_h, new_w = int(h / zoom_factor), int(w / zoom_factor)
        if new_h < 1 or new_w < 1:
            return frame

        y1 = max(0, (h - new_h) // 2)
        x1 = max(0, (w - new_w) // 2)
        y2 = min(h, y1 + new_h)
        x2 = min(w, x1 + new_w)
        cropped = frame[y1:y2, x1:x2]

        from PIL import Image
        return np.array(Image.fromarray(cropped).resize((w, h), Image.LANCZOS))


class MotionBlurEngine:
    def __init__(self):
        self.config = MotionBlurConfig()

    def apply_motion_blur(self, frames: List[np.ndarray], cut_frames: List[int]) -> List[np.ndarray]:
        if not self.config.enabled or len(frames) < 2:
            return frames

        result = frames.copy()
        blur_radius = max(1, int(self.config.blur_strength * 10))

        for cut_idx in cut_frames:
            if 1 <= cut_idx < len(frames) - 1:
                prev = frames[cut_idx - 1].astype(np.float32)
                curr = frames[cut_idx].astype(np.float32)
                next_f = frames[cut_idx + 1].astype(np.float32)

                blended = np.zeros_like(curr)
                for s in range(self.config.samples):
                    t = s / (self.config.samples - 1)
                    if t < 0.5:
                        blended += prev * (1 - t * 2) + curr * (t * 2)
                    else:
                        blended += curr * (2 - t * 2) + next_f * (t * 2 - 1)
                blended /= self.config.samples
                result[cut_idx] = np.clip(blended, 0, 255).astype(np.uint8)

                if cut_idx > 0:
                    result[cut_idx - 1] = cv2_motion_blur_directional(
                        result[cut_idx - 1], blur_radius, 0
                    )
                if cut_idx < len(frames) - 1:
                    result[cut_idx + 1] = cv2_motion_blur_directional(
                        result[cut_idx + 1], blur_radius, 0
                    )

        return result

    def apply_directional_blur(self, frame: np.ndarray, angle: float, strength: float) -> np.ndarray:
        if not self.config.enabled or strength < 0.01:
            return frame
        kernel_size = max(3, int(strength * 20) | 1)
        return cv2_motion_blur_directional(frame, kernel_size, angle)


class ViralEffectsEngine:
    def __init__(self):
        self.fast_cut = FastCutEngine()
        self.transitions = TransitionEngine()
        self.dynamic_zoom = DynamicZoomEngine()
        self.motion_blur = MotionBlurEngine()

    def process_video(
        self,
        frames: List[np.ndarray],
        beat_frames: Optional[List[int]] = None,
        beat_timestamps: Optional[List[float]] = None,
        fps: int = 30,
    ) -> Tuple[List[np.ndarray], Dict[str, Any]]:
        metadata = {}
        num_frames = len(frames)

        cut_points = self.fast_cut.compute_cut_points(num_frames, fps, beat_timestamps)
        metadata["cut_points"] = cut_points

        frames, applied_cuts = self.fast_cut.apply_fast_cuts(frames)
        metadata["applied_cuts"] = applied_cuts

        frames = self.motion_blur.apply_motion_blur(frames, cut_points)

        zoom_factors = self.dynamic_zoom.compute_zoom_factors(len(frames), fps, beat_frames)
        zoomed_frames = []
        for i, frame in enumerate(frames):
            zf = zoom_factors[min(i, len(zoom_factors) - 1)]
            zoomed = self.dynamic_zoom.apply_zoom(frame, zf)
            zoomed_frames.append(zoomed)
        frames = zoomed_frames

        transitioned = [frames[0]]
        for i in range(1, len(frames)):
            if i - 1 < len(cut_points):
                trans_type = self.transitions.random_transition()
            else:
                trans_type = TransitionType.CUT
            for step in range(5):
                p = step / 5
                frame = self.transitions.apply_transition(
                    frames[i - 1], frames[i], p, trans_type
                )
            transitioned.append(frames[i])
        frames = transitioned

        metadata["num_frames"] = len(frames)
        metadata["fast_cuts_applied"] = len(cut_points)
        metadata["avg_zoom"] = float(np.mean(zoom_factors))

        return frames, metadata


def cv2_gaussian_blur(img: np.ndarray, ksize: int) -> np.ndarray:
    from PIL import Image, ImageFilter
    return np.array(Image.fromarray(img).filter(ImageFilter.GaussianBlur(radius=ksize // 2)))


def cv2_motion_blur_horizontal(img: np.ndarray, ksize: int) -> np.ndarray:
    h, w = img.shape[:2]
    kernel = np.zeros((ksize, ksize))
    kernel[ksize // 2, :] = 1.0 / ksize
    from PIL import Image
    from scipy.ndimage import convolve
    result = np.zeros_like(img)
    for c in range(3):
        result[:, :, c] = convolve(img[:, :, c], kernel, mode='reflect')
    return result.astype(np.uint8)


def cv2_motion_blur_directional(img: np.ndarray, ksize: int, angle: float) -> np.ndarray:
    if ksize < 3:
        return img
    ksize = ksize | 1
    kernel = np.zeros((ksize, ksize))
    center = ksize // 2
    angle_rad = np.radians(angle)
    for i in range(ksize):
        offset = i - center
        x = int(round(center + offset * np.cos(angle_rad)))
        y = int(round(center + offset * np.sin(angle_rad)))
        if 0 <= x < ksize and 0 <= y < ksize:
            kernel[y, x] = 1.0
    kernel /= kernel.sum()
    from scipy.ndimage import convolve
    result = np.zeros_like(img)
    for c in range(3):
        result[:, :, c] = convolve(img[:, :, c], kernel, mode='reflect')
    return result.astype(np.uint8)
