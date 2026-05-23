import torch
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import random


class TransitionType(Enum):
    CUT = "cut"
    FADE_IN = "fade_in"
    FADE_OUT = "fade_out"
    CROSS_DISSOLVE = "cross_dissolve"
    WIPE_LEFT = "wipe_left"
    WIPE_RIGHT = "wipe_right"
    WIPE_UP = "wipe_up"
    WIPE_DOWN = "wipe_down"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    SLIDE_LEFT = "slide_left"
    SLIDE_RIGHT = "slide_right"
    SLIDE_UP = "slide_up"
    SLIDE_DOWN = "slide_down"
    ROTATE = "rotate"
    BURN = "burn"
    GLITCH = "glitch"
    RADIAL_WIPE = "radial_wipe"
    CUBIC_BEZIER = "cubic_bezier"


class HookType(Enum):
    QUESTION = "question"
    SHOCK = "shock"
    MYSTERY = "mystery"
    EMOTION = "emotion"
    CONTRAST = "contrast"
    VISUAL_SPECTACLE = "visual_spectacle"
    PRODUCT_REVEAL = "product_reveal"
    BEFORE_AFTER = "before_after"
    TRANSFORMATION = "transformation"
    STORY_START = "story_start"


@dataclass
class SceneSegment:
    prompt: str
    duration: float
    transition_in: TransitionType = TransitionType.CUT
    transition_out: TransitionType = TransitionType.CUT
    transition_duration: float = 0.3
    camera_movement: str = "static"
    emotion: str = "neutral"
    intensity: float = 0.5
    color_grading: str = "cinematic"
    hook: Optional[HookType] = None
    music_beat_markers: List[float] = field(default_factory=list)


@dataclass
class Storyboard:
    segments: List[SceneSegment] = field(default_factory=list)
    total_duration: float = 0.0
    emotional_arc: List[str] = field(default_factory=list)
    music_tempo: float = 120.0


class SceneComposer:
    def __init__(self):
        self.transition_effects = self._init_transition_effects()

    def _init_transition_effects(self) -> Dict[TransitionType, str]:
        return {
            TransitionType.CUT: "Instant cut - no transition frame",
            TransitionType.FADE_IN: "Gradual fade from black",
            TransitionType.FADE_OUT: "Gradual fade to black",
            TransitionType.CROSS_DISSOLVE: "Smooth crossfade between scenes",
            TransitionType.WIPE_LEFT: "Wipe from right to left",
            TransitionType.WIPE_RIGHT: "Wipe from left to right",
            TransitionType.ZOOM_IN: "Zoom into next scene",
            TransitionType.ZOOM_OUT: "Zoom out from previous scene",
            TransitionType.SLIDE_LEFT: "Slide out left, slide in from right",
            TransitionType.GLITCH: "Digital glitch effect transition",
            TransitionType.RADIAL_WIPE: "Radial wipe from center",
        }

    def compose_storyboard(self, prompt: str, duration: float, style: str = "cinematic") -> Storyboard:
        segments = self._parse_into_segments(prompt, duration, style)
        emotional_arc = self._build_emotional_arc(segments)

        if len(segments) <= 1:
            segment = segments[0]
            segment.transition_in = TransitionType.FADE_IN
            segment.transition_out = TransitionType.FADE_OUT
            segment.transition_duration = min(0.5, duration * 0.1)

        return Storyboard(
            segments=segments,
            total_duration=duration,
            emotional_arc=emotional_arc,
        )

    def compose_social_media_video(
        self, prompt: str, duration: float = 15.0, platform: str = "tiktok"
    ) -> Storyboard:
        segments = []
        platform_duration = duration

        if platform == "tiktok" or platform == "reels":
            hook_duration = platform_duration * 0.2
            main_duration = platform_duration * 0.6
            outro_duration = platform_duration * 0.2

            segments.append(SceneSegment(
                prompt=f"Hook: {prompt}",
                duration=hook_duration,
                transition_in=TransitionType.FADE_IN,
                transition_out=TransitionType.CROSS_DISSOLVE,
                camera_movement="dynamic_zoom",
                emotion="excitement",
                intensity=0.9,
                color_grading="hdr",
                hook=HookType.VISUAL_SPECTACLE,
            ))
            segments.append(SceneSegment(
                prompt=prompt,
                duration=main_duration,
                transition_in=TransitionType.CROSS_DISSOLVE,
                transition_out=TransitionType.CROSS_DISSOLVE,
                camera_movement="orbital",
                emotion="joy",
                intensity=0.7,
                color_grading="cinematic",
            ))
            segments.append(SceneSegment(
                prompt=f"Call to action: {prompt}",
                duration=outro_duration,
                transition_in=TransitionType.CROSS_DISSOLVE,
                transition_out=TransitionType.FADE_OUT,
                camera_movement="dolly_in",
                emotion="excitement",
                intensity=0.8,
                color_grading="teal_orange",
            ))

        elif platform == "shorts":
            hook_duration = platform_duration * 0.15
            main_duration = platform_duration * 0.7
            outro_duration = platform_duration * 0.15

            segments.append(SceneSegment(
                prompt=f"Hook: {prompt}",
                duration=hook_duration,
                transition_in=TransitionType.FADE_IN,
                transition_out=TransitionType.CROSS_DISSOLVE,
                camera_movement="dolly_zoom",
                emotion="surprise",
                intensity=0.9,
                color_grading="hdr",
                hook=HookType.SHOCK,
            ))
            segments.append(SceneSegment(
                prompt=prompt,
                duration=main_duration,
                transition_in=TransitionType.CROSS_DISSOLVE,
                transition_out=TransitionType.CROSS_DISSOLVE,
                camera_movement="track_right",
                emotion="excitement",
                intensity=0.8,
                color_grading="cinematic",
            ))
            segments.append(SceneSegment(
                prompt=f"Outro: {prompt}",
                duration=outro_duration,
                transition_in=TransitionType.CROSS_DISSOLVE,
                transition_out=TransitionType.FADE_OUT,
                camera_movement="dolly_out",
                emotion="joy",
                intensity=0.7,
                color_grading="warm",
            ))

        return Storyboard(segments=segments, total_duration=duration, music_tempo=140.0)

    def _parse_into_segments(self, prompt: str, duration: float, style: str) -> List[SceneSegment]:
        prompt_lower = prompt.lower()
        segments = []

        luxury_keywords = ["luxury", "premium", "elegant", "sophisticated", "high-end", "designer", "exclusive"]
        fashion_keywords = ["fashion", "model", "runway", "couture", "style", "outfit", "wear", "dress", "clothing"]
        tech_keywords = ["tech", "technology", "gadget", "smartphone", "laptop", "device", "digital", "future"]
        perfume_keywords = ["perfume", "fragrance", "scent", "cologne", "aroma"]
        ad_keywords = ["advertisement", "commercial", "product", "showcase", "display", "promotion"]
        motivational_keywords = ["motivational", "inspirational", "success", "dream", "achieve", "never give up", "winner"]
        anime_keywords = ["anime", "manga", "japanese", "kawaii"]

        is_luxury = any(k in prompt_lower for k in luxury_keywords)
        is_fashion = any(k in prompt_lower for k in fashion_keywords)
        is_tech = any(k in prompt_lower for k in tech_keywords)
        is_perfume = any(k in prompt_lower for k in perfume_keywords)
        is_ad = any(k in prompt_lower for k in ad_keywords)
        is_motivational = any(k in prompt_lower for k in motivational_keywords)
        is_anime = any(k in prompt_lower for k in anime_keywords)

        if is_luxury or is_perfume:
            seg_duration = duration / 4
            segments = [
                SceneSegment(prompt=f"Dark elegant reveal: {prompt}", duration=seg_duration, camera_movement="dolly_in", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="mystery", intensity=0.6, color_grading="teal_orange"),
                SceneSegment(prompt=f"Product beauty shot: {prompt}", duration=seg_duration, camera_movement="orbit", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="joy", intensity=0.8, color_grading="warm"),
                SceneSegment(prompt=f"Lifestyle scene: {prompt}", duration=seg_duration, camera_movement="track_right", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="love", intensity=0.7, color_grading="cinematic"),
                SceneSegment(prompt=f"Hero shot: {prompt}", duration=seg_duration, camera_movement="dolly_zoom", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=0.9, color_grading="hdr"),
            ]
        elif is_fashion:
            seg_duration = duration / 5
            segments = [
                SceneSegment(prompt=f"Runway entrance: {prompt}", duration=seg_duration, camera_movement="track_left", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="excitement", intensity=0.8, color_grading="cinematic"),
                SceneSegment(prompt=f"Close-up detail: {prompt}", duration=seg_duration, camera_movement="dolly_in", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="surprise", intensity=0.7, color_grading="warm"),
                SceneSegment(prompt=f"Walking shot: {prompt}", duration=seg_duration, camera_movement="track_right", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="joy", intensity=0.6, color_grading="cinematic"),
                SceneSegment(prompt=f"Dynamic pose: {prompt}", duration=seg_duration, camera_movement="orbit", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="excitement", intensity=0.9, color_grading="hdr"),
                SceneSegment(prompt=f"Final frame: {prompt}", duration=seg_duration, camera_movement="static", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="love", intensity=0.8, color_grading="teal_orange"),
            ]
        elif is_tech:
            seg_duration = duration / 4
            segments = [
                SceneSegment(prompt=f"Product reveal: {prompt}", duration=seg_duration, camera_movement="dolly_zoom", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="surprise", intensity=0.9, color_grading="cool"),
                SceneSegment(prompt=f"Feature highlight: {prompt}", duration=seg_duration, camera_movement="orbit", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="excitement", intensity=0.7, color_grading="cinematic"),
                SceneSegment(prompt=f"In use: {prompt}", duration=seg_duration, camera_movement="handheld", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="joy", intensity=0.6, color_grading="hdr"),
                SceneSegment(prompt=f"Hero moment: {prompt}", duration=seg_duration, camera_movement="crane_up", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=1.0, color_grading="cool"),
            ]
        elif is_motivational:
            seg_duration = duration / 3
            segments = [
                SceneSegment(prompt=f"Struggle: {prompt}", duration=seg_duration, camera_movement="handheld", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="sadness", intensity=0.4, color_grading="vintage"),
                SceneSegment(prompt=f"Rise: {prompt}", duration=seg_duration, camera_movement="crane_up", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="excitement", intensity=0.8, color_grading="cinematic"),
                SceneSegment(prompt=f"Triumph: {prompt}", duration=seg_duration, camera_movement="dolly_out", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="joy", intensity=1.0, color_grading="warm"),
            ]
        elif is_anime:
            segments = [SceneSegment(prompt=prompt, duration=duration, camera_movement="pan_right", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=0.8, color_grading="cinematic")]
        else:
            segments = [SceneSegment(prompt=prompt, duration=duration, camera_movement="steadycam", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.FADE_OUT, emotion="neutral", intensity=0.5, color_grading="cinematic")]

        return segments

    def _build_emotional_arc(self, segments: List[SceneSegment]) -> List[str]:
        return [s.emotion for s in segments]

    def generate_hook(self, prompt: str, hook_type: HookType = HookType.QUESTION) -> str:
        hooks = {
            HookType.QUESTION: [
                f"Want to see something incredible? {prompt}",
                f"Can you imagine? {prompt}",
                f"What if I told you... {prompt}",
                f"Ready for this? {prompt}",
            ],
            HookType.SHOCK: [
                f"This will blow your mind: {prompt}",
                f"You won't believe this: {prompt}",
                f"Wait for it... {prompt}",
                f"UNREAL: {prompt}",
            ],
            HookType.MYSTERY: [
                f"Something incredible is about to happen... {prompt}",
                f"The secret behind {prompt}",
                f"Unveiling: {prompt}",
            ],
            HookType.EMOTION: [
                f"Beautiful: {prompt}",
                f"This touched my heart: {prompt}",
                f"Pure magic: {prompt}",
            ],
            HookType.CONTRAST: [
                f"From ordinary to extraordinary: {prompt}",
                f"Before and after: {prompt}",
                f"The transformation: {prompt}",
            ],
            HookType.VISUAL_SPECTACLE: [
                f"Visual masterpiece: {prompt}",
                f"Pure cinema: {prompt}",
                f"Shot on AI: {prompt}",
            ],
            HookType.PRODUCT_REVEAL: [
                f"Introducing: {prompt}",
                f"The future of {prompt}",
                f"This changes everything: {prompt}",
            ],
            HookType.TRANSFORMATION: [
                f"From concept to reality: {prompt}",
                f"The making of {prompt}",
                f"Evolution of {prompt}",
            ],
        }
        return random.choice(hooks.get(hook_type, hooks[HookType.QUESTION]))

    def apply_transition(
        self,
        frame1: np.ndarray,
        frame2: np.ndarray,
        transition: TransitionType,
        progress: float,
    ) -> np.ndarray:
        h, w = frame1.shape[:2]
        progress = np.clip(progress, 0, 1)

        if transition == TransitionType.CUT:
            return frame2 if progress > 0.5 else frame1

        elif transition == TransitionType.CROSS_DISSOLVE:
            return ((1 - progress) * frame1.astype(np.float32) + progress * frame2.astype(np.float32)).astype(np.uint8)

        elif transition == TransitionType.FADE_IN:
            return (frame2.astype(np.float32) * progress).astype(np.uint8) if progress < 1 else frame2

        elif transition == TransitionType.FADE_OUT:
            return (frame1.astype(np.float32) * (1 - progress)).astype(np.uint8) if progress < 1 else np.zeros_like(frame1)

        elif transition == TransitionType.WIPE_LEFT:
            x = int(w * progress)
            result = frame1.copy()
            result[:, :x] = frame2[:, :x]
            return result

        elif transition == TransitionType.WIPE_RIGHT:
            x = int(w * (1 - progress))
            result = frame1.copy()
            result[:, x:] = frame2[:, x:]
            return result

        elif transition == TransitionType.WIPE_UP:
            y = int(h * progress)
            result = frame1.copy()
            result[:y, :] = frame2[:y, :]
            return result

        elif transition == TransitionType.WIPE_DOWN:
            y = int(h * (1 - progress))
            result = frame1.copy()
            result[y:, :] = frame2[y:, :]
            return result

        elif transition == TransitionType.ZOOM_IN:
            scale = 1 + progress * 0.3
            ch, cw = h // 2, w // 2
            nh, nw = int(h / scale), int(w / scale)
            y1, x1 = ch - nh // 2, cw - nw // 2
            cropped = frame2[y1:y1+nh, x1:x1+nw]
            from PIL import Image
            resized = np.array(Image.fromarray(cropped).resize((w, h), Image.LANCZOS))
            return ((1 - progress) * frame1.astype(np.float32) + progress * resized.astype(np.float32)).astype(np.uint8)

        elif transition == TransitionType.SLIDE_LEFT:
            offset = int(w * progress)
            result = frame1.copy()
            result[:, :w-offset] = frame1[:, offset:]
            result[:, w-offset:] = frame2[:, :offset]
            return result

        elif transition == TransitionType.SLIDE_RIGHT:
            offset = int(w * progress)
            result = frame1.copy()
            result[:, offset:] = frame1[:, :w-offset]
            result[:, :offset] = frame2[:, w-offset:]
            return result

        elif transition == TransitionType.GLITCH:
            result = frame1.copy()
            num_lines = int(20 * progress)
            for _ in range(num_lines):
                y = np.random.randint(0, h)
                line_h = np.random.randint(2, 15)
                offset = int(np.random.randint(-20, 20) * progress)
                if y + line_h < h:
                    if offset > 0:
                        result[y:y+line_h, offset:] = frame2[y:y+line_h, :w-offset]
                    else:
                        result[y:y+line_h, :w+offset] = frame2[y:y+line_h, -offset:]
            return result

        elif transition == TransitionType.RADIAL_WIPE:
            cy, cx = h // 2, w // 2
            max_radius = np.sqrt(cx**2 + cy**2)
            Y, X = np.ogrid[:h, :w]
            dist = np.sqrt((X - cx)**2 + (Y - cy)**2)
            radius = max_radius * progress
            mask = dist <= radius
            result = frame1.copy()
            result[mask] = frame2[mask]
            return result

        return frame2

    def get_transition_list(self) -> List[Dict[str, str]]:
        return [
            {"id": t.value, "name": t.name.replace("_", " ").title(), "description": desc}
            for t, desc in self.transition_effects.items()
        ]

    def get_hook_types(self) -> List[Dict[str, str]]:
        return [
            {"id": h.value, "name": h.name.replace("_", " ").title()}
            for h in HookType
        ]

    def generate_beat_synchronized_segments(
        self, prompt: str, bpm: float, total_beats: int, style: str = "cinematic"
    ) -> Storyboard:
        beat_duration = 60.0 / bpm
        segments = []

        for beat in range(total_beats):
            intensity = 0.5 + 0.5 * np.sin(beat * np.pi / 4)
            camera_choices = ["dolly_in", "dolly_out", "track_left", "track_right", "orbit", "crane_up", "crane_down", "static", "pan_right", "tilt_up"]
            cam = camera_choices[beat % len(camera_choices)]
            transition_choices = list(TransitionType)
            trans = transition_choices[beat % len(transition_choices)]

            segments.append(SceneSegment(
                prompt=f"{prompt} (beat {beat + 1})",
                duration=beat_duration,
                camera_movement=cam,
                transition_in=trans,
                transition_out=TransitionType.CUT,
                emotion="excitement" if intensity > 0.7 else "neutral",
                intensity=intensity,
                color_grading="hdr" if intensity > 0.7 else "cinematic",
            ))

        return Storyboard(segments=segments, total_duration=beat_duration * total_beats, music_tempo=bpm)

    def create_luxury_product_ad_storyboard(self, product_name: str, duration: float = 15.0) -> Storyboard:
        seg_duration = duration / 5
        segments = [
            SceneSegment(prompt=f"Dark premium background with gold particles, {product_name} silhouette emerging from shadows", duration=seg_duration, camera_movement="dolly_in", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="mystery", intensity=0.6, color_grading="teal_orange", hook=HookType.MYSTERY),
            SceneSegment(prompt=f"Extreme close-up {product_name}, shallow depth of field, luxury textures, gold reflections", duration=seg_duration, camera_movement="dolly_zoom", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="surprise", intensity=0.8, color_grading="warm"),
            SceneSegment(prompt=f"{product_name} rotating slowly on elegant pedestal, dramatic rim lighting, sparkle effects", duration=seg_duration, camera_movement="orbit", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="joy", intensity=0.7, color_grading="hdr"),
            SceneSegment(prompt=f"Lifestyle shot with {product_name}, elegant model, luxury environment, natural elegance", duration=seg_duration, camera_movement="track_right", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="love", intensity=0.9, color_grading="cinematic"),
            SceneSegment(prompt=f"{product_name} final hero shot, brand logo fade in, tagline, luxurious finish", duration=seg_duration, camera_movement="static", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=1.0, color_grading="teal_orange", hook=HookType.PRODUCT_REVEAL),
        ]
        return Storyboard(segments=segments, total_duration=duration, emotional_arc=["mystery", "surprise", "joy", "love", "excitement"])

    def create_perfume_commercial_storyboard(self, perfume_name: str, duration: float = 15.0) -> Storyboard:
        seg_duration = duration / 4
        segments = [
            SceneSegment(prompt=f"Golden hour sunset over mediterranean sea, warm glow, romantic atmosphere", duration=seg_duration, camera_movement="crane_up", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CROSS_DISSOLVE, emotion="love", intensity=0.7, color_grading="warm", hook=HookType.EMOTION),
            SceneSegment(prompt=f"Elegant perfume bottle {perfume_name} with light catching crystal, water droplets, luxury", duration=seg_duration, camera_movement="dolly_in", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="surprise", intensity=0.8, color_grading="hdr"),
            SceneSegment(prompt=f"Beautiful woman in flowing dress, wind blowing hair, golden field, {perfume_name} aura", duration=seg_duration, camera_movement="track_left", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CROSS_DISSOLVE, emotion="love", intensity=0.9, color_grading="cinematic"),
            SceneSegment(prompt=f"{perfume_name} bottle center frame, light particles, brand name reveals, elegant finish", duration=seg_duration, camera_movement="dolly_zoom", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=1.0, color_grading="teal_orange"),
        ]
        return Storyboard(segments=segments, total_duration=duration)

    def create_fashion_reel_storyboard(self, collection: str, duration: float = 15.0) -> Storyboard:
        seg_duration = duration / 6
        segments = [
            SceneSegment(prompt=f"Runway lights flashing, {collection} first look, model walking, dramatic entrance", duration=seg_duration, camera_movement="track_right", transition_in=TransitionType.FADE_IN, transition_out=TransitionType.CUT, emotion="excitement", intensity=0.9, color_grading="hdr", hook=HookType.VISUAL_SPECTACLE),
            SceneSegment(prompt=f"Close-up {collection} fabric texture, details, craftsmanship, luxury materials", duration=seg_duration, camera_movement="dolly_in", transition_in=TransitionType.CUT, transition_out=TransitionType.CUT, emotion="surprise", intensity=0.7, color_grading="cinematic"),
            SceneSegment(prompt=f"Full body shot {collection} model, confident walk, urban backdrop, street style", duration=seg_duration, camera_movement="track_left", transition_in=TransitionType.CUT, transition_out=TransitionType.CROSS_DISSOLVE, emotion="joy", intensity=0.8, color_grading="teal_orange"),
            SceneSegment(prompt=f"{collection} detail close-up accessories, jewelry, shoes, premium quality", duration=seg_duration, camera_movement="orbit", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.CUT, emotion="surprise", intensity=0.6, color_grading="warm"),
            SceneSegment(prompt=f"Group shot all looks {collection}, synchronized walk, powerful, fierce", duration=seg_duration, camera_movement="crane_down", transition_in=TransitionType.CUT, transition_out=TransitionType.CROSS_DISSOLVE, emotion="excitement", intensity=1.0, color_grading="hdr"),
            SceneSegment(prompt=f"Final look {collection} model striking pose, brand logo, collection name reveal", duration=seg_duration, camera_movement="dolly_zoom", transition_in=TransitionType.CROSS_DISSOLVE, transition_out=TransitionType.FADE_OUT, emotion="excitement", intensity=1.0, color_grading="cinematic"),
        ]
        return Storyboard(segments=segments, total_duration=duration)

    def apply_fast_cuts(self, frames: List[np.ndarray], cut_interval: int = 12) -> List[np.ndarray]:
        return [frames[i] for i in range(0, len(frames), cut_interval)]

    def apply_motion_blur_on_cuts(self, frames: List[np.ndarray], cut_frames: List[int]) -> List[np.ndarray]:
        result = frames.copy()
        for cut_idx in cut_frames:
            if 0 < cut_idx < len(frames) - 1:
                prev = frames[cut_idx - 1].astype(np.float32)
                curr = frames[cut_idx].astype(np.float32)
                next_f = frames[cut_idx + 1].astype(np.float32)
                blended = (prev * 0.3 + curr * 0.4 + next_f * 0.3).astype(np.uint8)
                result[cut_idx] = blended
        return result
