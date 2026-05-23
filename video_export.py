import torch
import numpy as np
import subprocess
import tempfile
import os
from typing import List, Optional, Tuple
from pathlib import Path
from PIL import Image


class VideoExporter:
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.codec_map = {
            "mp4": ("libx264", "mp4"),
            "webm": ("libvpx-vp9", "webm"),
            "avi": ("libx264", "avi"),
            "mov": ("libx264", "mov"),
            "gif": (None, "gif"),
        }

        self.resolution_map = {
            "720p": (1280, 720),
            "1080p": (1920, 1080),
            "1440p": (2560, 1440),
            "2160p": (3840, 2160),
            "4K": (3840, 2160),
            "8K": (7680, 4320),
        }

        self.aspect_ratios = {
            "16:9": (16, 9),
            "4:3": (4, 3),
            "1:1": (1, 1),
            "9:16": (9, 16),
            "2.35:1": (2.35, 1),
        }

        self.social_media_formats = {
            "youtube": {"resolution": "1080p", "fps": 30, "aspect": "16:9", "codec": "mp4"},
            "tiktok": {"resolution": "1080p", "fps": 30, "aspect": "9:16", "codec": "mp4"},
            "instagram_reel": {"resolution": "1080p", "fps": 30, "aspect": "9:16", "codec": "mp4"},
            "instagram_post": {"resolution": "1080p", "fps": 30, "aspect": "1:1", "codec": "mp4"},
            "twitter": {"resolution": "720p", "fps": 30, "aspect": "16:9", "codec": "mp4"},
            "linkedin": {"resolution": "1080p", "fps": 30, "aspect": "16:9", "codec": "mp4"},
            "facebook": {"resolution": "1080p", "fps": 30, "aspect": "16:9", "codec": "mp4"},
        }

    def export_video(
        self,
        frames: List[np.ndarray],
        output_path: str,
        fps: int = 30,
        codec: str = "mp4",
        audio_path: Optional[str] = None,
        resolution: Optional[Tuple[int, int]] = None,
        quality: int = 23,
    ) -> str:
        if resolution:
            frames = [self._resize_frame(f, resolution) for f in frames]

        output_path = str(self.output_dir / output_path)
        if not output_path.endswith(f".{codec}"):
            output_path += f".{codec}"

        codec_name, ext = self.codec_map.get(codec, ("libx264", "mp4"))
        output_path = str(Path(output_path).with_suffix(f".{ext}"))

        if codec == "gif":
            return self._export_gif(frames, output_path, fps)

        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            temp_path = tmp.name

        height, width = frames[0].shape[:2]

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{width}x{height}",
            "-pix_fmt", "rgb24",
            "-r", str(fps),
            "-i", "-",
            "-c:v", codec_name or "libx264",
            "-preset", "slow",
            "-crf", str(quality),
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
        ]

        if audio_path and os.path.exists(audio_path):
            cmd.extend(["-i", audio_path, "-c:a", "aac", "-shortest"])

        cmd.append(temp_path)

        process = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        for frame in frames:
            if frame.dtype != np.uint8:
                frame = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
            if frame.shape[2] == 4:
                frame = frame[:, :, :3]
            process.stdin.write(frame.tobytes())

        process.stdin.close()
        process.wait()

        if audio_path and os.path.exists(audio_path):
            final_path = str(Path(output_path).with_suffix(".mp4"))
            subprocess.run([
                "ffmpeg", "-y",
                "-i", temp_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                final_path,
            ], check=True, capture_output=True)
            os.unlink(temp_path)
            return final_path

        os.rename(temp_path, output_path)
        return output_path

    def export_frames(
        self,
        frames: List[np.ndarray],
        output_dir: str,
        format: str = "png",
        quality: int = 95,
    ) -> List[str]:
        output_dir = self.output_dir / output_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        paths = []
        for i, frame in enumerate(frames):
            if frame.dtype != np.uint8:
                frame = (np.clip(frame, 0, 1) * 255).astype(np.uint8)

            img = Image.fromarray(frame)
            path = output_dir / f"frame_{i:06d}.{format}"
            img.save(str(path), quality=quality)
            paths.append(str(path))

        return paths

    def export_for_social_media(
        self,
        frames: List[np.ndarray],
        platform: str,
        fps: int = 30,
        audio_path: Optional[str] = None,
    ) -> str:
        fmt = self.social_media_formats.get(platform)
        if not fmt:
            raise ValueError(f"Unknown platform: {platform}")

        resolution = self.resolution_map[fmt["resolution"]]
        output_path = f"{platform}_video.{fmt['codec']}"

        return self.export_video(
            frames=frames,
            output_path=output_path,
            fps=fps,
            codec=fmt["codec"],
            audio_path=audio_path,
            resolution=resolution,
        )

    def _export_gif(self, frames: List[np.ndarray], output_path: str, fps: int) -> str:
        pil_frames = []
        for frame in frames:
            if frame.dtype != np.uint8:
                frame = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
            pil_frames.append(Image.fromarray(frame))

        pil_frames[0].save(
            output_path,
            save_all=True,
            append_images=pil_frames[1:],
            duration=1000 // fps,
            loop=0,
            optimize=True,
        )
        return output_path

    def _resize_frame(self, frame: np.ndarray, resolution: Tuple[int, int]) -> np.ndarray:
        from PIL import Image
        img = Image.fromarray(frame)
        img_resized = img.resize(resolution, Image.LANCZOS)
        return np.array(img_resized)

    def get_supported_formats(self) -> List[str]:
        return list(self.codec_map.keys())

    def get_supported_resolutions(self) -> List[str]:
        return list(self.resolution_map.keys())

    def get_social_platforms(self) -> List[str]:
        return list(self.social_media_formats.keys())

    def add_watermark(
        self,
        video_path: str,
        watermark_path: str,
        position: str = "bottom_right",
    ) -> str:
        pos_map = {
            "top_left": "10:10",
            "top_right": "W-w-10:10",
            "bottom_left": "10:H-h-10",
            "bottom_right": "W-w-10:H-h-10",
            "center": "(W-w)/2:(H-h)/2",
        }
        overlay_pos = pos_map.get(position, "W-w-10:H-h-10")

        output_path = str(self.output_dir / f"watermarked_{Path(video_path).name}")

        subprocess.run([
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", watermark_path,
            "-filter_complex", f"overlay={overlay_pos}",
            "-c:a", "copy",
            output_path,
        ], check=True, capture_output=True)

        return output_path

    def add_text_overlay(
        self,
        video_path: str,
        text: str,
        font_size: int = 24,
        position: str = "bottom",
    ) -> str:
        pos_map = {
            "top": "x=(w-text_w)/2:y=10",
            "bottom": "x=(w-text_w)/2:y=h-th-10",
            "center": "x=(w-text_w)/2:y=(h-text_h)/2",
        }
        draw_pos = pos_map.get(position, "x=(w-text_w)/2:y=h-th-10")

        output_path = str(self.output_dir / f"text_{Path(video_path).name}")

        subprocess.run([
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", f"drawtext=text='{text}':fontsize={font_size}:fontcolor=white:{draw_pos}:box=1:boxcolor=black@0.5:boxborderw=5",
            "-c:a", "copy",
            output_path,
        ], check=True, capture_output=True)

        return output_path
