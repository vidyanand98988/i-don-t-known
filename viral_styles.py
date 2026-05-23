from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ViralStyleConfig:
    name: str
    description: str
    duration: float = 15.0
    fps: int = 30
    resolution: str = "1080p"
    aspect_ratio: str = "9:16"
    color_grading: str = "cinematic"
    lighting: str = "studio"
    mood: str = "excitement"
    music_style: str = "epic"
    camera_movement: str = "dynamic"
    transition_style: str = "glitch"
    cut_speed: str = "fast"
    text_style: str = "bold"
    hook_enabled: bool = True
    captions_enabled: bool = True
    product_highlight: bool = False
    beat_sync: bool = True
    motion_blur: bool = True
    dynamic_zoom: bool = True
    num_segments: int = 5
    segment_descriptions: List[str] = field(default_factory=list)
    effects: Dict[str, Any] = field(default_factory=dict)
    music_tempo: int = 120


LUXURY_AD_STYLE = ViralStyleConfig(
    name="luxury_ad",
    description="High-end luxury advertisement with elegant transitions, gold tones, and premium feel",
    duration=15.0,
    color_grading="teal_orange",
    lighting="studio",
    mood="sophistication",
    music_style="epic",
    camera_movement="orbit",
    transition_style="light_leak",
    cut_speed="medium",
    text_style="cinematic",
    hook_enabled=True,
    product_highlight=True,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=True,
    num_segments=5,
    music_tempo=100,
    segment_descriptions=[
        "Mysterious dark reveal with gold particles floating in dim light",
        "Extreme close-up of product texture, shallow depth of field",
        "Product rotating slowly with elegant lighting and reflections",
        "Lifestyle shot showing product in luxurious environment",
        "Hero shot with brand logo reveal and tagline",
    ],
    effects={
        "glow_color": [255, 215, 0],
        "glow_intensity": 0.7,
        "particle_effect": "gold_dust",
        "color_palette": ["gold", "black", "cream"],
        "product_highlight": {
            "type": "glow",
            "color": [255, 215, 0],
            "intensity": 0.8,
        },
    },
)

PERFUME_COMMERCIAL_STYLE = ViralStyleConfig(
    name="perfume_commercial",
    description="Sensual, dreamy perfume commercial with golden hour lighting and romantic atmosphere",
    duration=15.0,
    color_grading="warm",
    lighting="golden_hour",
    mood="romance",
    music_style="romantic",
    camera_movement="track_right",
    transition_style="dream",
    cut_speed="slow",
    text_style="cinematic",
    hook_enabled=True,
    product_highlight=True,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=False,
    num_segments=4,
    music_tempo=70,
    segment_descriptions=[
        "Golden hour sunset over mediterranean sea with warm glow",
        "Elegant perfume bottle with light catching crystal droplets",
        "Beautiful figure in flowing dress, wind blowing through hair",
        "Perfume bottle center frame with light particles and brand name",
    ],
    effects={
        "glow_color": [255, 200, 150],
        "glow_intensity": 0.5,
        "particle_effect": "light_particles",
        "color_palette": ["gold", "peach", "cream"],
        "product_highlight": {
            "type": "sparkle",
            "color": [255, 255, 200],
            "intensity": 0.6,
        },
    },
)

TECH_PRODUCT_AD_STYLE = ViralStyleConfig(
    name="tech_product_ad",
    description="Sleek tech product advertisement with futuristic feel, cool tones, and dynamic transitions",
    duration=15.0,
    color_grading="cool",
    lighting="studio",
    mood="excitement",
    music_style="electronic",
    camera_movement="orbit",
    transition_style="glitch",
    cut_speed="fast",
    text_style="bold",
    hook_enabled=True,
    product_highlight=True,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=True,
    num_segments=5,
    music_tempo=128,
    segment_descriptions=[
        "Sleek product reveal from darkness with glowing edge lights",
        "Close-up of premium materials and craftsmanship details",
        "Product features demonstrated with UI overlay animations",
        "Product in use showing real-world benefit",
        "Hero shot with specs overlay and tagline",
    ],
    effects={
        "glow_color": [0, 200, 255],
        "glow_intensity": 0.6,
        "particle_effect": "tech_particles",
        "color_palette": ["cyan", "dark_blue", "silver"],
        "product_highlight": {
            "type": "light_burst",
            "color": [100, 200, 255],
            "intensity": 0.7,
        },
    },
)

FASHION_REEL_STYLE = ViralStyleConfig(
    name="fashion_reel",
    description="High-energy fashion reel with runway-style cuts, vibrant colors, and model focus",
    duration=15.0,
    color_grading="hdr",
    lighting="studio",
    mood="excitement",
    music_style="electronic",
    camera_movement="track_left",
    transition_style="whip_pan",
    cut_speed="fast",
    text_style="bold",
    hook_enabled=True,
    product_highlight=False,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=True,
    num_segments=6,
    music_tempo=130,
    segment_descriptions=[
        "Runway entrance with dramatic lighting and flashing cameras",
        "Close-up of fabric texture and clothing details",
        "Full body shot with confident walk in urban setting",
        "Detail close-up of accessories and footwear",
        "Group shot with synchronized powerful walk",
        "Final pose with brand logo and collection name",
    ],
    effects={
        "glow_color": [255, 255, 255],
        "glow_intensity": 0.5,
        "particle_effect": "sparkle",
        "color_palette": ["black", "white", "red"],
        "transition_effects": ["whip_pan", "glitch", "light_leak"],
    },
)

ANIME_EDIT_STYLE = ViralStyleConfig(
    name="anime_edit",
    description="Anime-style edit with vibrant cel-shaded colors, dramatic effects, and energy",
    duration=15.0,
    color_grading="hdr",
    lighting="dramatic",
    mood="excitement",
    music_style="action",
    camera_movement="dolly_zoom",
    transition_style="glitch",
    cut_speed="fast",
    text_style="bold",
    hook_enabled=True,
    product_highlight=False,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=True,
    num_segments=4,
    music_tempo=140,
    segment_descriptions=[
        "Epic establishing shot with dramatic sky and particle effects",
        "Character close-up with intense expression and energy aura",
        "Action sequence with fast cuts and impact effects",
        "Climactic moment with full power display",
    ],
    effects={
        "glow_color": [255, 100, 255],
        "glow_intensity": 0.8,
        "particle_effect": "energy",
        "color_palette": ["neon_pink", "cyan", "purple"],
        "screen_shake": True,
        "speed_lines": True,
        "impact_frames": True,
    },
)

MOTIVATIONAL_EDIT_STYLE = ViralStyleConfig(
    name="motivational_edit",
    description="Inspirational motivational edit with emotional arc from struggle to triumph",
    duration=15.0,
    color_grading="cinematic",
    lighting="dramatic",
    mood="inspiration",
    music_style="epic",
    camera_movement="crane_up",
    transition_style="crossfade",
    cut_speed="medium",
    text_style="cinematic",
    hook_enabled=True,
    product_highlight=False,
    beat_sync=True,
    motion_blur=True,
    dynamic_zoom=True,
    num_segments=3,
    music_tempo=120,
    segment_descriptions=[
        "Struggle montage with moody lighting and determination",
        "Rising action with increasing intensity and energy",
        "Triumphant finale with wide shot and inspirational message",
    ],
    effects={
        "glow_color": [255, 200, 50],
        "glow_intensity": 0.6,
        "color_palette": ["warm_gold", "dark", "bright"],
        "emotional_arc": ["sadness", "determination", "triumph"],
        "text_overlays": True,
        "quote_display": True,
    },
)


class ViralStyleManager:
    def __init__(self):
        self.styles: Dict[str, ViralStyleConfig] = {
            "luxury_ad": LUXURY_AD_STYLE,
            "perfume_commercial": PERFUME_COMMERCIAL_STYLE,
            "tech_product_ad": TECH_PRODUCT_AD_STYLE,
            "fashion_reel": FASHION_REEL_STYLE,
            "anime_edit": ANIME_EDIT_STYLE,
            "motivational_edit": MOTIVATIONAL_EDIT_STYLE,
        }

    def get_style(self, name: str) -> Optional[ViralStyleConfig]:
        return self.styles.get(name)

    def get_all_styles(self) -> Dict[str, Dict[str, Any]]:
        return {
            name: {
                "name": style.name,
                "description": style.description,
                "duration": style.duration,
                "color_grading": style.color_grading,
                "music_style": style.music_style,
                "camera_movement": style.camera_movement,
                "cut_speed": style.cut_speed,
                "effects": style.effects,
            }
            for name, style in self.styles.items()
        }

    def detect_style_from_prompt(self, prompt: str) -> str:
        prompt_lower = prompt.lower()

        luxury_keywords = ["luxury", "premium", "elegant", "sophisticated", "high-end", "designer", "exclusive", "expensive", "opulent"]
        perfume_keywords = ["perfume", "fragrance", "scent", "cologne", "aroma", "spray"]
        tech_keywords = ["tech", "technology", "gadget", "smartphone", "laptop", "device", "digital", "future", "innovation"]
        fashion_keywords = ["fashion", "model", "runway", "couture", "style", "outfit", "wear", "dress", "clothing"]
        anime_keywords = ["anime", "manga", "japanese", "kawaii", "anime-style", "cel-shaded"]
        motivational_keywords = ["motivational", "inspirational", "success", "dream", "achieve", "never give up", "winner", "hustle", "grind"]

        scores = {
            "luxury_ad": sum(2 for k in luxury_keywords if k in prompt_lower),
            "perfume_commercial": sum(3 for k in perfume_keywords if k in prompt_lower),
            "tech_product_ad": sum(2 for k in tech_keywords if k in prompt_lower),
            "fashion_reel": sum(2 for k in fashion_keywords if k in prompt_lower),
            "anime_edit": sum(3 for k in anime_keywords if k in prompt_lower),
            "motivational_edit": sum(2 for k in motivational_keywords if k in prompt_lower),
        }

        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return "luxury_ad"

    def get_style_config(self, style_name: str) -> ViralStyleConfig:
        return self.styles.get(style_name, LUXURY_AD_STYLE)

    def get_default_style(self) -> ViralStyleConfig:
        return LUXURY_AD_STYLE
