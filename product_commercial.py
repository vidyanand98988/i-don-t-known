import numpy as np
from typing import List, Optional, Tuple, Dict
from dataclasses import dataclass, field
from enum import Enum


class CommercialType(Enum):
    AMAZON_PRODUCT = "amazon_product"
    PERFUME = "perfume"
    COSMETIC = "cosmetic"
    TECH_LAUNCH = "tech_launch"
    LUXURY_BRAND = "luxury_brand"


@dataclass
class CommercialConfig:
    commercial_type: CommercialType = CommercialType.LUXURY_BRAND
    product_name: str = ""
    brand_name: str = ""
    tagline: str = ""
    duration: float = 15.0
    resolution: Tuple[int, int] = (1080, 1920)
    fps: int = 30
    lighting_style: str = "luxury"
    camera_style: str = "orbit"
    background_music: str = "epic"
    slow_motion: bool = True
    macro_shots: bool = True
    particle_effects: bool = True
    gold_reflections: bool = False
    water_splash: bool = False
    rotating_product: bool = True
    brand_logo_animation: bool = True
    color_palette: List[str] = field(default_factory=lambda: ["gold", "black", "white"])


@dataclass
class CommercialSegment:
    name: str
    duration: float
    camera_movement: str
    lighting: str
    effects: List[str]
    transition: str
    description: str


COMMERCIAL_STORYBOARDS = {
    CommercialType.AMAZON_PRODUCT: [
        CommercialSegment("Product Reveal", 3.0, "dolly_in", "studio", ["fade_in", "soft_glow"], "fade_in", "Product emerges from white backdrop with soft lighting"),
        CommercialSegment("Feature Close-up", 4.0, "macro", "bright", ["zoom", "sparkle"], "crossfade", "Macro shots of key features and materials"),
        CommercialSegment("In-Use Demo", 4.0, "handheld", "natural", ["motion_blur"], "slide", "Product being used in real environment"),
        CommercialSegment("Lifestyle", 2.5, "track_right", "golden_hour", ["bokeh", "particles"], "crossfade", "Lifestyle context with beautiful background"),
        CommercialSegment("Hero Finale", 1.5, "static", "studio", ["light_burst", "logo_reveal"], "zoom_blur", "Final hero shot with price, rating, and CTA"),
    ],
    CommercialType.PERFUME: [
        CommercialSegment("Mysterious Opening", 2.5, "dolly_zoom", "dramatic", ["fog", "dark_glow"], "fade_in", "Fog and mystery, bottle silhouette emerges"),
        CommercialSegment("Liquid Beauty", 3.0, "macro", "golden_hour", ["water_splash", "gold_reflection"], "light_leak", "Golden liquid splashing in slow motion"),
        CommercialSegment("Bottle Detail", 3.5, "orbit", "studio", ["sparkle", "lens_flare"], "crossfade", "Bottle rotating with light catching crystal"),
        CommercialSegment("Lifestyle Dream", 4.0, "track_right", "golden_hour", ["dream", "particles"], "dream", "Beautiful scene with natural elegance"),
        CommercialSegment("Brand Moment", 2.0, "dolly_in", "studio", ["logo_reveal", "light_burst"], "glitch", "Brand name and tagline with dramatic finish"),
    ],
    CommercialType.COSMETIC: [
        CommercialSegment("Fresh Start", 2.0, "crane_down", "bright", ["bubbles", "soft_glow"], "fade_in", "Product in pristine environment with fresh feeling"),
        CommercialSegment("Texture Close-up", 3.5, "macro", "studio", ["macro_zoom", "droplets"], "zoom_blur", "Incredible close-up of product texture and consistency"),
        CommercialSegment("Application", 4.0, "dolly_in", "natural", ["slow_motion", "skin_glow"], "crossfade", "Product being applied with visible results"),
        CommercialSegment("Transformation", 3.5, "orbit", "golden_hour", ["glow", "sparkle"], "light_leak", "Before and after transformation with radiant glow"),
        CommercialSegment("Beautiful Result", 2.0, "dolly_out", "golden_hour", ["logo_reveal", "particles"], "fade_out", "Final look with brand message"),
    ],
    CommercialType.TECH_LAUNCH: [
        CommercialSegment("Mystery Build", 2.0, "crane_up", "dark", ["neon_glow", "tech_lines"], "fade_in", "Sleek silhouette with pulsing light in darkness"),
        CommercialSegment("Material Reveal", 3.0, "macro", "cool", ["metal_reflection", "sparkle"], "glitch", "Premium materials revealed in extreme detail"),
        CommercialSegment("Feature Highlights", 4.0, "orbit", "studio", ["ui_overlay", "light_burst"], "slide", "Key features demonstrated with UI animations"),
        CommercialSegment("Real World Power", 3.5, "handheld", "natural", ["motion_blur", "speed_lines"], "whip_pan", "Product performing in real-world scenarios"),
        CommercialSegment("Hero Moment", 2.5, "dolly_zoom", "studio", ["logo_reveal", "light_burst", "sparkle"], "glitch", "Final hero shot with specs and release date"),
    ],
    CommercialType.LUXURY_BRAND: [
        CommercialSegment("Dark Elegance", 3.0, "dolly_in", "dramatic", ["gold_particles", "dark_glow"], "fade_in", "Opulent darkness with floating gold particles"),
        CommercialSegment("Craftsmanship", 3.5, "macro", "studio", ["gold_reflection", "sparkle"], "crossfade", "Extreme close-ups of exquisite craftsmanship"),
        CommercialSegment("The Experience", 4.0, "orbit", "golden_hour", ["dream", "particles", "bokeh"], "light_leak", "Luxurious lifestyle in breathtaking setting"),
        CommercialSegment("Heritage", 2.5, "track_right", "warm", ["vintage_glow", "texture"], "crossfade", "Heritage and tradition imagery with warm tones"),
        CommercialSegment("Iconic Finale", 2.0, "dolly_zoom", "dramatic", ["logo_reveal", "light_burst", "gold"], "burn", "Iconic logo reveal with powerful tagline"),
    ],
}


class ProductCommercialEngine:
    def __init__(self):
        self.config = CommercialConfig()

    def generate_storyboard(self, commercial_type: CommercialType) -> List[CommercialSegment]:
        return COMMERCIAL_STORYBOARDS.get(commercial_type, COMMERCIAL_STORYBOARDS[CommercialType.LUXURY_BRAND])

    def build_prompts(self, product_name: str, brand_name: str, tagline: str,
                      commercial_type: CommercialType) -> List[str]:
        storyboard = self.generate_storyboard(commercial_type)
        prompts = []
        for seg in storyboard:
            prompt = f"{seg.description}, {product_name} by {brand_name}"
            prompt += f", {seg.lighting} lighting, {seg.camera_movement} camera"
            prompt += f", cinematic, premium, high-end, 8K, photorealistic"
            if self.config.slow_motion:
                prompt += ", slow motion"
            if self.config.particle_effects:
                prompt += ", floating particles, atmospheric"
            if "gold" in seg.effects or "gold_reflection" in seg.effects:
                prompt += ", gold reflections, warm metallic tones"
            if "water_splash" in seg.effects:
                prompt += ", water splash, liquid droplets, slow motion splash"
            if "macro" in seg.camera_movement or "macro" in seg.effects:
                prompt += ", macro photography, extreme close-up, shallow depth of field"
            prompts.append(prompt)
        return prompts

    def get_lighting_config(self, commercial_type: CommercialType, segment: CommercialSegment) -> Dict:
        configs = {
            "luxury": {
                "type": "studio",
                "intensity": 1.5,
                "temperature": 5000,
                "softness": 0.7,
                "three_point": True,
                "rim_light": True,
                "volumetric": True,
            },
            "dramatic": {
                "type": "dramatic",
                "intensity": 2.0,
                "temperature": 3200,
                "softness": 0.2,
                "three_point": False,
                "rim_light": True,
                "volumetric": True,
            },
            "golden_hour": {
                "type": "golden_hour",
                "intensity": 1.2,
                "temperature": 4500,
                "softness": 0.8,
                "three_point": False,
                "rim_light": True,
                "volumetric": False,
            },
            "studio": {
                "type": "studio",
                "intensity": 1.0,
                "temperature": 5500,
                "softness": 0.5,
                "three_point": True,
                "rim_light": False,
                "volumetric": False,
            },
            "cool": {
                "type": "cool",
                "intensity": 1.3,
                "temperature": 6500,
                "softness": 0.4,
                "three_point": True,
                "rim_light": True,
                "volumetric": False,
            },
            "bright": {
                "type": "bright",
                "intensity": 1.8,
                "temperature": 5500,
                "softness": 0.9,
                "three_point": False,
                "rim_light": False,
                "volumetric": False,
            },
        }
        return configs.get(segment.lighting, configs["studio"])

    def apply_luxury_color_grading(self, frame: np.ndarray, style: str = "teal_orange") -> np.ndarray:
        result = frame.astype(np.float32) / 255.0

        if style == "teal_orange":
            shadows = np.array([0.15, 0.35, 0.50])
            highlights = np.array([1.0, 0.65, 0.30])
            luminance = result.mean(axis=2, keepdims=True)
            result = result * (1 - luminance * 0.3) + (shadows * (1 - luminance) + highlights * luminance) * 0.3

        elif style == "warm_gold":
            warm = np.array([1.12, 0.98, 0.85])
            result *= warm

        elif style == "cool_sleek":
            cool = np.array([0.88, 0.95, 1.05])
            result *= cool

        contrast = 1.15
        result = (result - 0.5) * contrast + 0.5

        sat = 0.9
        gray = result.mean(axis=2, keepdims=True)
        result = gray + sat * (result - gray)

        result = np.clip(result, 0, 1)
        return (result * 255).astype(np.uint8)

    def apply_gold_reflections(self, frame: np.ndarray, intensity: float = 0.3) -> np.ndarray:
        h, w = frame.shape[:2]
        Y, X = np.ogrid[:h, :w]
        cx, cy = w // 2, h // 3
        dist = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        glow = np.exp(-dist / (min(h, w) * 0.15))
        glow = np.clip(glow * intensity, 0, 1)

        gold_color = np.array([255, 215, 0], dtype=np.float32)
        for c in range(3):
            frame[:, :, c] = np.clip(
                frame[:, :, c].astype(np.float32) + glow * gold_color[c] * 0.3,
                0, 255
            ).astype(np.uint8)
        return frame

    def apply_floating_particles(self, frame: np.ndarray, time: float, count: int = 30) -> np.ndarray:
        h, w = frame.shape[:2]
        result = frame.copy()
        np.random.seed(int(time * 100))
        for _ in range(count):
            x = int(np.random.uniform(0, w))
            y = int(np.random.uniform(0, h))
            size = int(np.random.uniform(1, 3))
            alpha = 0.3 + 0.7 * np.sin(time * 2 + x * 0.01 + y * 0.01)
            if alpha > 0.5:
                color = int(200 * alpha), int(180 * alpha), int(100 * alpha)
                for dx in range(-size, size + 1):
                    for dy in range(-size, size + 1):
                        if dx * dx + dy * dy <= size * size:
                            px, py = x + dx, y + dy
                            if 0 <= px < w and 0 <= py < h:
                                result[py, px] = np.clip(
                                    result[py, px].astype(int) + [color[0], color[1], color[2]],
                                    0, 255
                                ).astype(np.uint8)
        return result

    def apply_water_splash(self, frame: np.ndarray, time: float) -> np.ndarray:
        h, w = frame.shape[:2]
        result = frame.copy()
        cx, cy = w // 2, h // 2

        for _ in range(20):
            angle = np.random.uniform(0, 2 * np.pi)
            speed = np.random.uniform(5, 20)
            t_offset = np.random.uniform(0, 0.5)
            r = speed * max(0, np.sin((time + t_offset) * 5))
            x = int(cx + r * np.cos(angle))
            y = int(cy + r * np.sin(angle))
            if 0 <= x < w and 0 <= y < h:
                drop_size = max(1, int(r * 0.3))
                for dx in range(-drop_size, drop_size + 1):
                    for dy in range(-drop_size, drop_size + 1):
                        if dx * dx + dy * dy <= drop_size * drop_size:
                            px, py = x + dx, y + dy
                            if 0 <= px < w and 0 <= py < h:
                                brightness = 255 - int(r * 8)
                                result[py, px] = np.clip(
                                    result[py, px].astype(int) + [brightness, brightness, brightness],
                                    0, 255
                                ).astype(np.uint8)
        return result

    def apply_macro_dof(self, frame: np.ndarray, focus_center: Tuple[int, int]) -> np.ndarray:
        h, w = frame.shape[:2]
        fx, fy = focus_center
        Y, X = np.ogrid[:h, :w]
        dist = np.sqrt((X - fx) ** 2 + (Y - fy) ** 2)
        blur_amount = np.clip(dist / (min(h, w) * 0.15), 0, 1)

        from PIL import Image, ImageFilter
        pil = Image.fromarray(frame)
        blurred = np.array(pil.filter(ImageFilter.GaussianBlur(radius=8)))

        blur_amount_3d = np.stack([blur_amount] * 3, axis=-1)
        result = (frame.astype(np.float32) * (1 - blur_amount_3d) +
                  blurred.astype(np.float32) * blur_amount_3d)
        return np.clip(result, 0, 255).astype(np.uint8)

    def render_brand_logo(self, frame: np.ndarray, brand_name: str, time: float,
                          position: str = "center") -> np.ndarray:
        from PIL import Image, ImageDraw, ImageFont
        result = frame.copy()
        pil_img = Image.fromarray(result)
        draw = ImageDraw.Draw(pil_img)
        h, w = frame.shape[:2]

        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
            bold_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 72)
        except (IOError, OSError):
            font = ImageFont.load_default()
            bold_font = font

        alpha = min(1.0, time * 0.5)
        if position == "center":
            bbox = draw.textbbox((0, 0), brand_name, font=bold_font)
            x = (w - (bbox[2] - bbox[0])) // 2
            y = h // 2 - 50
        elif position == "bottom":
            bbox = draw.textbbox((0, 0), brand_name, font=font)
            x = (w - (bbox[2] - bbox[0])) // 2
            y = h - 150
        else:
            x, y = 50, 50

        gold_color = (int(255 * alpha), int(215 * alpha), int(0 * alpha))
        for dx, dy in [(2, 2), (-2, -2), (2, -2), (-2, 2)]:
            draw.text((x + dx, y + dy), brand_name, fill=(0, 0, 0, int(128 * alpha)), font=bold_font)
        draw.text((x, y), brand_name, fill=gold_color, font=bold_font)

        if time > 1.5 and brand_name:
            tagline = "LUXURY REDEFINED"
            bbox = draw.textbbox((0, 0), tagline, font=font)
            tx = (w - (bbox[2] - bbox[0])) // 2
            ty = y + 80
            tag_alpha = max(0, min(1.0, (time - 1.5) * 0.5))
            draw.text((tx, ty), tagline, fill=(255, 255, 255, int(200 * tag_alpha)), font=font)

        return np.array(pil_img)

    def apply_rotating_product_effect(self, frame: np.ndarray, angle: float) -> np.ndarray:
        from PIL import Image
        pil_img = Image.fromarray(frame)
        rotated = pil_img.rotate(angle * 30, expand=False, center=(frame.shape[1] // 2, frame.shape[0] // 2),
                                 fillcolor=(0, 0, 0))
        return np.array(rotated)

    def generate_commercial_pipeline_config(self, product_name: str, brand_name: str,
                                            tagline: str, commercial_type: CommercialType) -> Dict:
        storyboard = self.generate_storyboard(commercial_type)
        segment_prompts = self.build_prompts(product_name, brand_name, tagline, commercial_type)

        return {
            "commercial_type": commercial_type.value,
            "product_name": product_name,
            "brand_name": brand_name,
            "tagline": tagline,
            "segments": [
                {
                    "name": seg.name,
                    "duration": seg.duration,
                    "camera_movement": seg.camera_movement,
                    "lighting": self.get_lighting_config(commercial_type, seg),
                    "transition": seg.transition,
                    "effects": seg.effects,
                    "prompt": segment_prompts[i],
                }
                for i, seg in enumerate(storyboard)
            ],
            "total_duration": sum(s.duration for s in storyboard),
            "color_grading": "teal_orange" if commercial_type in [CommercialType.LUXURY_BRAND, CommercialType.PERFUME] else "cool_sleek",
            "particle_effects": self.config.particle_effects,
            "gold_reflections": "gold" in str(storyboard),
            "music_style": self._get_music_style(commercial_type),
        }

    def _get_music_style(self, commercial_type: CommercialType) -> str:
        mapping = {
            CommercialType.AMAZON_PRODUCT: "upbeat",
            CommercialType.PERFUME: "romantic",
            CommercialType.COSMETIC: "happy",
            CommercialType.TECH_LAUNCH: "electronic",
            CommercialType.LUXURY_BRAND: "epic",
        }
        return mapping.get(commercial_type, "epic")
