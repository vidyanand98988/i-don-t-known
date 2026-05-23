import numpy as np
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, field
from enum import Enum


class HookType(Enum):
    VISUAL_SPECTACLE = "visual_spectacle"
    SHOCK = "shock"
    MYSTERY = "mystery"
    EMOTION = "emotion"
    QUESTION = "question"
    CONTRAST = "contrast"
    PRODUCT_REVEAL = "product_reveal"
    TRANSFORMATION = "transformation"
    STORY_START = "story_start"
    PATTERN_INTERRUPT = "pattern_interrupt"


@dataclass
class HookConfig:
    type: HookType = HookType.VISUAL_SPECTACLE
    duration: float = 2.5
    intensity: float = 0.9
    camera_movement: str = "dynamic_zoom"
    transition_in: str = "fade_in"
    transition_out: str = "glitch"
    color_grading: str = "hdr"
    sound_design: str = "impact"
    text_overlay: bool = True
    emoji_overlay: bool = True
    speed_ramp: str = "fast_in"
    music_intro: bool = True


@dataclass
class HookTemplate:
    text: str
    visual_description: str
    hook_type: HookType
    suggested_camera: str
    suggested_lighting: str
    effectiveness_score: float = 0.8


HOOK_TEMPLATES: Dict[str, List[HookTemplate]] = {
    "luxury": [
        HookTemplate("True luxury has a new name.", "Dark fade in, gold particles emerge, product silhouette", HookType.MYSTERY, "dolly_in", "dramatic", 0.9),
        HookTemplate("Not everyone can have it.", "Slow reveal through frosted glass, champagne bubble bokeh", HookType.PRODUCT_REVEAL, "dolly_zoom", "studio", 0.85),
        HookTemplate("Perfection, reimagined.", "Mirror reflection shot, elegant spin reveal", HookType.VISUAL_SPECTACLE, "orbit", "golden_hour", 0.88),
        HookTemplate("The wait is over.", "Light burst from darkness, product materializes", HookType.SHOCK, "dolly_out", "dramatic", 0.92),
    ],
    "perfume": [
        HookTemplate("What does success smell like?", "Golden liquid swirling in slow motion, light catching droplets", HookType.QUESTION, "macro", "golden_hour", 0.9),
        HookTemplate("One spritz changes everything.", "Mist cloud forming in air, slow motion particles", HookType.TRANSFORMATION, "dolly_in", "soft", 0.87),
        HookTemplate("Irresistible.", "Woman's hair flowing in wind, golden hour field", HookType.EMOTION, "track_right", "golden_hour", 0.85),
        HookTemplate("Chemistry in a bottle.", "Molecules forming, liquid splashes in ultra slow motion", HookType.VISUAL_SPECTACLE, "macro", "studio", 0.88),
    ],
    "tech": [
        HookTemplate("The future is here.", "Sleek metal reveal, screen lights up, interface glows", HookType.PRODUCT_REVEAL, "dolly_zoom", "studio", 0.91),
        HookTemplate("This changes everything.", "Rapid cuts of features, dynamic transitions with UI elements", HookType.SHOCK, "handheld", "cool", 0.89),
        HookTemplate("You've never seen anything like this.", "Lens flare, product rotates with tech specs overlay", HookType.PATTERN_INTERRUPT, "orbit", "neon", 0.86),
        HookTemplate("Speed. Power. Elegance.", "Fast cuts, slow motion highlights, precision engineering shots", HookType.VISUAL_SPECTACLE, "dolly_in", "studio", 0.9),
    ],
    "fashion": [
        HookTemplate("Walk with confidence.", "Model striding towards camera, fabric flows, slow motion", HookType.VISUAL_SPECTACLE, "track_left", "studio", 0.88),
        HookTemplate("Style isn't just what you wear.", "Close-up of fabric texture, transitions to full outfit", HookType.EMOTION, "dolly_in", "golden_hour", 0.85),
        HookTemplate("Turn heads.", "Flash bulbs, model poses with dramatic lighting changes", HookType.SHOCK, "crane_up", "dramatic", 0.9),
        HookTemplate("Bold. Beautiful. You.", "Mirror reflection transformation, outfit change reveal", HookType.TRANSFORMATION, "orbit", "studio", 0.87),
    ],
    "anime": [
        HookTemplate("The legend awakens.", "Epic sky shot, dramatic clouds parting, beam of light", HookType.VISUAL_SPECTACLE, "crane_up", "dramatic", 0.92),
        HookTemplate("This power... it's overwhelming!", "Character powering up, energy aura, screen shake", HookType.SHOCK, "dolly_zoom", "neon", 0.9),
        HookTemplate("In a world of monsters...", "Wide shot of destroyed city, dramatic wind, lone figure", HookType.STORY_START, "crane_down", "moody", 0.88),
        HookTemplate("I'll protect everyone!", "Character close-up, determined eyes, sparkle effect", HookType.EMOTION, "dolly_in", "golden_hour", 0.86),
    ],
    "motivational": [
        HookTemplate("They said you couldn't.", "Grainy footage of struggle, black and white, rain", HookType.CONTRAST, "handheld", "moody", 0.9),
        HookTemplate("Most people quit here.", "Close-up of sweating face, heavy breathing, determination", HookType.PATTERN_INTERRUPT, "dolly_in", "dramatic", 0.88),
        HookTemplate("This is your wake-up call.", "Alarm clock smash cut, montage of champions", HookType.SHOCK, "crane_up", "golden_hour", 0.91),
        HookTemplate("What if you could fly?", "Slow motion jump, wings spread, sunrise behind", HookType.QUESTION, "crane_up", "golden_hour", 0.87),
    ],
}


class HookGenerator:
    def __init__(self):
        self.config = HookConfig()

    def get_hook_for_style(self, prompt: str, style: str) -> Tuple[HookTemplate, HookConfig]:
        prompt_lower = prompt.lower()
        style_templates = HOOK_TEMPLATES.get(style, HOOK_TEMPLATES.get("luxury", []))

        best_template = style_templates[0]
        best_score = 0

        for template in style_templates:
            score = 0
            for word in template.text.lower().split():
                if word in prompt_lower:
                    score += 1
            template_words = set(template.text.lower().split())
            prompt_words = set(prompt_lower.split())
            overlap = len(template_words & prompt_words)
            score += overlap * 0.5

            if score > best_score:
                best_score = score
                best_template = template

        hook_config = HookConfig(
            type=best_template.hook_type,
            intensity=best_template.effectiveness_score,
            camera_movement=best_template.suggested_camera,
            color_grading="hdr" if best_template.effectiveness_score > 0.88 else "cinematic",
        )

        return best_template, hook_config

    def generate_hook_text(self, prompt: str, style: str) -> str:
        template, _ = self.get_hook_for_style(prompt, style)
        words = prompt.split()
        if len(words) <= 2:
            return template.text
        return template.text

    def get_hook_visual_config(self, prompt: str, style: str, duration: float) -> Dict:
        template, hook_config = self.get_hook_for_style(prompt, style)

        return {
            "text": template.text,
            "hook_type": template.hook_type.value,
            "visual": template.visual_description,
            "duration": min(hook_config.duration, duration * 0.25),
            "camera": {
                "movement": hook_config.camera_movement,
                "speed": 1.5,
            },
            "visual_effects": {
                "color_grading": hook_config.color_grading,
                "intensity": hook_config.intensity,
                "sound_design": hook_config.sound_design,
                "text_overlay": hook_config.text_overlay,
                "emoji_overlay": hook_config.emoji_overlay,
                "speed_ramp": hook_config.speed_ramp,
            },
            "transition": {
                "in": hook_config.transition_in,
                "out": hook_config.transition_out,
                "duration": 0.2,
            },
        }

    def get_all_hooks_for_style(self, style: str) -> List[Dict]:
        templates = HOOK_TEMPLATES.get(style, [])
        return [
            {
                "text": t.text,
                "type": t.hook_type.value,
                "visual": t.visual_description,
                "effectiveness": t.effectiveness_score,
            }
            for t in templates
        ]
