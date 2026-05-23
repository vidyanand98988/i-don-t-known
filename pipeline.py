import torch
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import asyncio
from pathlib import Path


class GenerationStatus(Enum):
    QUEUED = "queued"
    ANALYZING_PROMPT = "analyzing_prompt"
    GENERATING_KEYFRAMES = "generating_keyframes"
    APPLYING_TEMPORAL_CONSISTENCY = "applying_temporal_consistency"
    PREDICTING_MOTION = "predicting_motion"
    APPLYING_CAMERA_CONTROLS = "applying_camera_controls"
    UPSCALING = "upscaling"
    GENERATING_AUDIO = "generating_audio"
    SYNCING_LIPS = "syncing_lips"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class GenerationConfig:
    prompt: str = ""
    negative_prompt: str = "blurry, low quality, distorted, ugly, deformed"
    style: str = "cinematic"
    fps: int = 30
    duration: float = 5.0
    resolution: str = "1080p"
    width: int = 1920
    height: int = 1080
    num_frames: int = 150
    camera_movement: str = "static"
    lighting: str = "natural"
    mood: str = "neutral"
    audio_type: Optional[str] = None
    music_style: Optional[str] = None
    lip_sync: bool = False
    slow_motion: bool = False
    slow_motion_factor: float = 2.0
    depth_simulation: bool = False
    object_tracking: bool = False
    multi_character: bool = False
    output_format: str = "mp4"
    quality: int = 23
    seed: Optional[int] = None

    class Config:
        arbitrary_types_allowed = True


@dataclass
class GenerationResult:
    task_id: str
    status: GenerationStatus
    progress: float = 0.0
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    frames: Optional[List[np.ndarray]] = None
    error: Optional[str] = None
    config: Optional[GenerationConfig] = None
    metrics: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


class VideoGenerationPipeline:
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

        from .prompt_understanding import PromptUnderstandingModel
        from .diffusion_transformer import DiffusionTransformerModel
        from .temporal_consistency import TemporalConsistencyModel
        from .motion_prediction import MotionPredictionModel
        from .gan_upscaling import GANUpscalingModel
        from .camera_control import CameraControlModel
        from .lip_sync import LipSyncModel
        from .audio_generation import AudioGenerationModel
        from .video_export import VideoExporter

        self.prompt_understanding = PromptUnderstandingModel()
        self.diffusion_transformer = DiffusionTransformerModel(device)
        self.temporal_consistency = TemporalConsistencyModel()
        self.motion_prediction = MotionPredictionModel(device=device)
        self.gan_upscaling = GANUpscalingModel(device)
        self.camera_control = CameraControlModel()
        self.lip_sync = LipSyncModel(device)
        self.audio_generation = AudioGenerationModel(device=device)
        self.video_exporter = VideoExporter(str(output_dir))

        self.tasks: Dict[str, GenerationResult] = {}
        self._task_counter = 0

    async def generate(self, config: GenerationConfig) -> str:
        self._task_counter += 1
        task_id = f"task_{int(time.time())}_{self._task_counter:04d}"

        result = GenerationResult(
            task_id=task_id,
            status=GenerationStatus.QUEUED,
            config=config,
        )
        self.tasks[task_id] = result

        asyncio.create_task(self._run_pipeline(task_id, config))
        return task_id

    async def _run_pipeline(self, task_id: str, config: GenerationConfig):
        result = self.tasks[task_id]
        start_time = time.time()

        try:
            result.status = GenerationStatus.ANALYZING_PROMPT
            result.progress = 0.05
            scene = self.prompt_understanding.parse_prompt(config.prompt)

            if config.style == "auto":
                config.style = scene.style
            if config.camera_movement == "auto":
                config.camera_movement = scene.camera_movement
            if config.lighting == "auto":
                config.lighting = scene.lighting
            if config.mood == "neutral" and scene.mood != "neutral":
                config.mood = scene.mood

            enhanced_prompt = self.prompt_understanding.generate_enhanced_prompt(scene)

            result.status = GenerationStatus.GENERATING_KEYFRAMES
            result.progress = 0.15

            num_keyframes = min(config.num_frames, 32)
            dummy_latents = torch.randn(
                1, 4, num_keyframes, config.height // 8, config.width // 8,
                device=self.device,
            )
            timesteps = torch.linspace(1.0, 0.0, 25, device=self.device)
            dummy_text_emb = torch.randn(1, 77, 768, device=self.device)

            latents = self.diffusion_transformer.generate_frames(
                dummy_latents, timesteps, dummy_text_emb
            )

            dummy_frames = torch.randn(num_keyframes, 3, config.height, config.width)

            result.status = GenerationStatus.APPLYING_TEMPORAL_CONSISTENCY
            result.progress = 0.35
            consistent_frames = self.temporal_consistency.enforce_consistency(dummy_frames)

            result.status = GenerationStatus.PREDICTING_MOTION
            result.progress = 0.50
            scene_features = torch.randn(512, device=self.device)
            camera_params = {
                "movement": config.camera_movement,
                "speed": 1.0,
            }
            motion_path = self.motion_prediction.predict_motion(
                consistent_frames[0], scene_features, camera_params,
                num_frames=config.num_frames,
            )

            result.status = GenerationStatus.APPLYING_CAMERA_CONTROLS
            result.progress = 0.60
            camera_path = self.camera_control.generate_camera_path(
                config.camera_movement,
                num_frames=config.num_frames,
            )

            result.status = GenerationStatus.UPSCALING
            result.progress = 0.75
            if config.resolution in ["4K", "2160p"]:
                upscaled = self.gan_upscaling.upscale(consistent_frames.unsqueeze(0))
                upscaled_frames = upscaled.squeeze(0)
            else:
                upscaled_frames = consistent_frames

            result.status = GenerationStatus.GENERATING_AUDIO
            result.progress = 0.85
            audio_path = None
            if config.audio_type == "music" or config.music_style:
                music = self.audio_generation.generate_music(
                    style=config.music_style or config.style,
                    duration=config.duration,
                )
                audio_path = str(self.output_dir / f"{task_id}_audio.wav")
                import soundfile as sf
                sf.write(audio_path, music, self.audio_generation.sample_rate)
            elif config.audio_type == "sound_effect":
                sound = self.audio_generation.generate_sound_effect(
                    self._infer_sound_effect(config.prompt),
                    duration=config.duration,
                )
                audio_path = str(self.output_dir / f"{task_id}_sfx.wav")
                import soundfile as sf
                sf.write(audio_path, sound, self.audio_generation.sample_rate)

            result.status = GenerationStatus.SYNCING_LIPS
            result.progress = 0.90
            if config.lip_sync and audio_path:
                audio_features = torch.randn(1, upscaled_frames.shape[0], 80)
                upscaled_frames = self.lip_sync.sync_lips(
                    upscaled_frames.unsqueeze(0),
                    audio_features,
                ).squeeze(0)

            result.status = GenerationStatus.EXPORTING
            result.progress = 0.95
            frames_np = []
            for f in upscaled_frames:
                f_np = f.cpu().numpy()
                if f_np.shape[0] == 3:
                    f_np = np.transpose(f_np, (1, 2, 0))
                f_np = np.clip(f_np, 0, 1)
                frames_np.append((f_np * 255).astype(np.uint8))

            if config.slow_motion:
                from .temporal_consistency import FrameInterpolator
                interpolator = FrameInterpolator()
                interpolated = []
                for i in range(len(frames_np) - 1):
                    interpolated.append(frames_np[i])
                    extra_frames = interpolator.interpolate_frames(
                        torch.from_numpy(frames_np[i]).float() / 255.0,
                        torch.from_numpy(frames_np[i + 1]).float() / 255.0,
                        num_interp=int(config.slow_motion_factor) - 1,
                    )
                    for ef in extra_frames[1:-1]:
                        interpolated.append((ef.numpy() * 255).astype(np.uint8))
                interpolated.append(frames_np[-1])
                frames_np = interpolated

            output_filename = f"{task_id}_output.{config.output_format}"
            video_path = self.video_exporter.export_video(
                frames=frames_np,
                output_path=output_filename,
                fps=config.fps,
                codec=config.output_format,
                audio_path=audio_path,
                quality=config.quality,
            )

            result.status = GenerationStatus.COMPLETED
            result.progress = 1.0
            result.video_path = video_path
            result.audio_path = audio_path
            result.frames = frames_np

            elapsed = time.time() - start_time
            result.metrics = {
                "total_time": elapsed,
                "num_frames": len(frames_np),
                "fps": config.fps,
                "duration": len(frames_np) / config.fps,
                "resolution": f"{config.width}x{config.height}",
                "device": self.device,
            }

        except Exception as e:
            result.status = GenerationStatus.FAILED
            result.error = str(e)
            result.metrics = {"error_time": time.time() - start_time}

    def _infer_sound_effect(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        sound_map = {
            "explosion": ["explosion", "explode", "bomb", "blast"],
            "gunshot": ["gun", "shot", "shoot", "bullet", "firearm"],
            "footsteps": ["footstep", "walk", "walking", "step"],
            "thunder": ["thunder", "storm", "lightning", "rain"],
            "rain": ["rain", "rainy", "raining", "downpour"],
            "wind": ["wind", "windy", "blowing"],
            "water_splash": ["water", "splash", "swim", "swimming", "dive"],
            "car_engine": ["car", "engine", "driving", "motor", "vehicle"],
            "birds": ["bird", "birds", "singing"],
            "sword_clash": ["sword", "clash", "fight", "battle", "war"],
            "magic_spell": ["magic", "spell", "wizard", "magical", "fantasy"],
            "door_open": ["door open", "opening door", "enter"],
            "door_close": ["door close", "closing door", "shut"],
            "glass_break": ["glass", "break", "shatter", "window break"],
            "alarm": ["alarm", "siren", "warning", "alert"],
        }
        for effect, keywords in sound_map.items():
            if any(kw in prompt_lower for kw in keywords):
                return effect
        return "ambience"

    def get_task_status(self, task_id: str) -> Optional[GenerationResult]:
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> List[Dict[str, Any]]:
        return [
            {
                "task_id": r.task_id,
                "status": r.status.value,
                "progress": r.progress,
                "error": r.error,
            }
            for r in self.tasks.values()
        ]
