import torch
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import asyncio
import json
from pathlib import Path


class ViralStatus(Enum):
    QUEUED = "queued"
    ANALYZING = "analyzing"
    GENERATING_HOOK = "generating_hook"
    GENERATING_SEGMENTS = "generating_segments"
    APPLYING_EFFECTS = "applying_effects"
    SYNCING_BEATS = "syncing_beats"
    GENERATING_CAPTIONS = "generating_captions"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ViralGenerationConfig:
    prompt: str = ""
    style: str = "luxury_ad"
    duration: float = 15.0
    fps: int = 30
    resolution: str = "1080p"
    aspect_ratio: str = "9:16"
    music_style: str = "auto"
    hook_enabled: bool = True
    captions_enabled: bool = True
    caption_style: str = "trending"
    fast_cuts: bool = True
    beat_sync: bool = True
    motion_blur: bool = True
    dynamic_zoom: bool = True
    product_highlight: bool = False
    transition_style: str = "auto"
    color_grading: str = "auto"
    lighting: str = "auto"
    mood: str = "auto"
    camera_movement: str = "auto"
    output_format: str = "mp4"
    quality: int = 23
    seed: Optional[int] = None
    background_music_path: Optional[str] = None


@dataclass
class ViralGenerationResult:
    task_id: str
    status: ViralStatus
    progress: float = 0.0
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    caption_data: Optional[Dict] = None
    error: Optional[str] = None
    config: Optional[ViralGenerationConfig] = None
    metrics: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


class ViralVideoPipeline:
    def __init__(
        self,
        device: str = "cuda",
        cache_dir: str = "./cache",
        output_dir: str = "./output",
    ):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.cache_dir = Path(cache_dir)
        self.output_dir = Path(output_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        from .viral_styles import ViralStyleManager
        from .viral_effects import ViralEffectsEngine
        from .beat_sync import BeatSyncEngine
        from .caption_generator import CaptionGenerator
        from .product_highlights import ProductHighlightEngine
        from .hook_generator import HookGenerator
        from .scene_composer import SceneComposer
        from .rendering_enhancer import RenderingEnhancer
        from .video_export import VideoExporter

        self.style_manager = ViralStyleManager()
        self.effects_engine = ViralEffectsEngine()
        self.beat_sync = BeatSyncEngine()
        self.caption_generator = CaptionGenerator()
        self.product_highlight = ProductHighlightEngine()
        self.hook_generator = HookGenerator()
        self.scene_composer = SceneComposer()
        self.rendering_enhancer = RenderingEnhancer(device)
        self.video_exporter = VideoExporter(str(output_dir))

        self.tasks: Dict[str, ViralGenerationResult] = {}
        self._task_counter = 0

    async def generate(self, config: ViralGenerationConfig) -> str:
        self._task_counter += 1
        task_id = f"viral_{int(time.time())}_{self._task_counter:04d}"

        result = ViralGenerationResult(
            task_id=task_id,
            status=ViralStatus.QUEUED,
            config=config,
        )
        self.tasks[task_id] = result

        asyncio.create_task(self._run_pipeline(task_id, config))
        return task_id

    async def _run_pipeline(self, task_id: str, config: ViralGenerationConfig):
        result = self.tasks[task_id]
        start_time = time.time()

        try:
            result.status = ViralStatus.ANALYZING
            result.progress = 0.05

            style_config = self.style_manager.get_style_config(config.style)
            if config.music_style == "auto":
                config.music_style = style_config.music_style
            if config.transition_style == "auto":
                config.transition_style = style_config.transition_style
            if config.color_grading == "auto":
                config.color_grading = style_config.color_grading
            if config.lighting == "auto":
                config.lighting = style_config.lighting
            if config.camera_movement == "auto":
                config.camera_movement = style_config.camera_movement
            if config.mood == "auto":
                config.mood = style_config.mood

            num_frames = int(config.duration * config.fps)
            segment_duration = config.duration / max(style_config.num_segments, 1)

            if config.beat_sync:
                music_audio = self.beat_sync.get_beat_synced_music(
                    style_config.music_tempo, config.duration
                )
                beat_info = self.beat_sync.analyze_audio(
                    music_audio, config.fps
                )
                beat_timestamps = beat_info.timestamps
                beat_frames = beat_info.beat_frames
            else:
                music_audio = np.zeros(int(44100 * config.duration))
                beat_timestamps = []
                beat_frames = []

            result.status = ViralStatus.GENERATING_HOOK
            result.progress = 0.15

            hook_text = config.prompt
            if config.hook_enabled:
                hook_template, hook_cfg = self.hook_generator.get_hook_for_style(
                    config.prompt, config.style
                )
                hook_text = hook_template.text
                hook_duration = min(hook_cfg.duration, config.duration * 0.25)
                hook_config_dict = self.hook_generator.get_hook_visual_config(
                    config.prompt, config.style, config.duration
                )

            result.status = ViralStatus.GENERATING_SEGMENTS
            result.progress = 0.30

            storyboard = self.scene_composer.compose_social_media_video(
                config.prompt, config.duration, "tiktok"
            )

            segments = []
            for i, seg in enumerate(storyboard.segments):
                seg_frames = int(seg.duration * config.fps)
                segment = np.zeros((seg_frames, 1920, 1080, 3), dtype=np.uint8)
                segment[:] = np.random.randint(20, 40, (1920, 1080, 3), dtype=np.uint8)
                segments.append(segment)

            result.status = ViralStatus.APPLYING_EFFECTS
            result.progress = 0.50

            all_frames = []
            for i, seg_frames in enumerate(segments):
                frames_list = [seg_frames[j] for j in range(len(seg_frames))]
                processed, fx_meta = self.effects_engine.process_video(
                    frames_list, beat_frames, beat_timestamps, config.fps
                )
                all_frames.extend(processed)

                progress = 0.50 + (i + 1) / len(segments) * 0.15
                result.progress = progress

            if config.product_highlight and (
                config.style in ["luxury_ad", "perfume_commercial", "tech_product_ad"]
            ):
                for i in range(min(30, len(all_frames))):
                    mid_frame = len(all_frames) // 3
                    if i == mid_frame:
                        continue
                    t = i / config.fps
                    highlight_cx = all_frames[i].shape[1] // 2
                    highlight_cy = all_frames[i].shape[0] // 2
                    all_frames[i] = self.product_highlight.apply_product_highlight(
                        all_frames[i], highlight_cx, highlight_cy, 80, t
                    )

            result.status = ViralStatus.SYNCING_BEATS
            result.progress = 0.70
            if config.beat_sync and beat_frames:
                edit_points = self.beat_sync.get_edit_points(
                    beat_info, config.fps, edits_per_beat=2
                )
                transition_schedule = self.beat_sync.create_transition_schedule(
                    beat_info, len(all_frames), config.fps
                )

            result.status = ViralStatus.GENERATING_CAPTIONS
            result.progress = 0.80

            caption_data = None
            if config.captions_enabled:
                caption_lines = self.caption_generator.generate_viral_captions(
                    config.prompt,
                    config.duration,
                    style_type=config.caption_style,
                    fps=config.fps,
                )
                caption_data = self.caption_generator.get_style_config(
                    caption_lines, 1080, 1920
                )

            result.status = ViralStatus.RENDERING
            result.progress = 0.90

            for i in range(len(all_frames)):
                frame = all_frames[i]
                if frame.shape[0] != 1920 or frame.shape[1] != 1080:
                    from PIL import Image
                    frame = np.array(Image.fromarray(frame).resize((1080, 1920), Image.LANCZOS))
                    all_frames[i] = frame

            for i in range(len(all_frames)):
                h, w = all_frames[i].shape[:2]
                Y, X = np.ogrid[:h, :w]
                vignette = 1 - 0.3 * ((X - w / 2) ** 2 + (Y - h / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
                vignette = np.clip(vignette, 0.7, 1.0)
                for c in range(3):
                    all_frames[i][:, :, c] = np.clip(
                        all_frames[i][:, :, c].astype(np.float32) * vignette, 0, 255
                    ).astype(np.uint8)

            if caption_data and config.captions_enabled:
                for i in range(len(all_frames)):
                    t = i / config.fps
                    all_frames[i] = self.caption_generator.render_caption_frame(
                        all_frames[i], caption_lines, t
                    )

            output_filename = f"{task_id}.{config.output_format}"
            audio_path = str(self.output_dir / f"{task_id}_audio.wav")

            import soundfile as sf
            sf.write(audio_path, music_audio, 44100)

            video_path = self.video_exporter.export_video(
                frames=all_frames,
                output_path=output_filename,
                fps=config.fps,
                codec=config.output_format,
                audio_path=audio_path,
                quality=config.quality,
            )

            result.status = ViralStatus.COMPLETED
            result.progress = 1.0
            result.video_path = video_path
            result.audio_path = audio_path
            result.caption_data = caption_data

            elapsed = time.time() - start_time
            result.metrics = {
                "total_time": round(elapsed, 2),
                "num_frames": len(all_frames),
                "fps": config.fps,
                "duration": len(all_frames) / config.fps,
                "resolution": "1080x1920",
                "style": config.style,
                "device": self.device,
                "hook_enabled": config.hook_enabled,
                "captions_generated": config.captions_enabled,
                "beat_synced": config.beat_sync,
            }

        except Exception as e:
            result.status = ViralStatus.FAILED
            result.error = str(e)
            result.metrics = {"error_time": round(time.time() - start_time, 2)}

    def get_task_status(self, task_id: str) -> Optional[ViralGenerationResult]:
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> List[Dict[str, Any]]:
        return [
            {
                "task_id": r.task_id,
                "status": r.status.value,
                "progress": r.progress,
                "error": r.error,
                "style": r.config.style if r.config else None,
                "video_url": f"/api/viral/download/{r.task_id}" if r.video_path else None,
            }
            for r in self.tasks.values()
        ]
