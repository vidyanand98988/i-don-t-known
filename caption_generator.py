import numpy as np
from typing import List, Optional, Tuple, Dict
from dataclasses import dataclass, field


@dataclass
class CaptionWord:
    text: str
    start_time: float
    end_time: float
    confidence: float = 1.0


@dataclass
class CaptionLine:
    words: List[CaptionWord] = field(default_factory=list)
    start_time: float = 0.0
    end_time: float = 0.0
    text: str = ""


@dataclass
class CaptionStyle:
    font_size: int = 48
    font_color: Tuple[int, int, int] = (255, 255, 255)
    stroke_color: Tuple[int, int, int] = (0, 0, 0)
    stroke_width: int = 2
    background_opacity: float = 0.0
    background_color: Tuple[int, int, int] = (0, 0, 0)
    position: str = "bottom"
    alignment: str = "center"
    animation: str = "fade"
    highlight_color: Optional[Tuple[int, int, int]] = None
    karaoke: bool = False
    word_by_word: bool = False
    font_path: Optional[str] = None


class CaptionGenerator:
    def __init__(self):
        self.style = CaptionStyle()

    def generate_captions_from_prompt(
        self,
        prompt: str,
        duration: float,
        fps: int = 30,
        beat_timestamps: Optional[List[float]] = None,
    ) -> List[CaptionLine]:
        words = prompt.split()
        if len(words) == 0:
            return []

        lines = []
        words_per_line = max(3, min(7, len(words) // 3 + 1))
        segments = self._segment_duration(duration, len(words), words_per_line)

        word_idx = 0
        for seg_start, seg_end in segments:
            if word_idx >= len(words):
                break
            line_words = []
            for _ in range(words_per_line):
                if word_idx >= len(words):
                    break
                word = words[word_idx]
                word_duration = (seg_end - seg_start) / min(words_per_line, len(words) - word_idx + 1)
                word_start = seg_start + (word_idx % words_per_line) * word_duration

                if beat_timestamps:
                    nearest_beat = min(beat_timestamps, key=lambda b: abs(b - word_start))
                    word_start = nearest_beat if abs(nearest_beat - word_start) < 0.15 else word_start

                word_end = min(word_start + word_duration, seg_end)
                line_words.append(CaptionWord(text=word, start_time=word_start, end_time=word_end))
                word_idx += 1

            lines.append(CaptionLine(
                words=line_words,
                start_time=seg_start,
                end_time=seg_end,
                text=" ".join(w.text for w in line_words),
            ))

        return lines

    def _segment_duration(self, duration: float, num_words: int, words_per_line: int) -> List[Tuple[float, float]]:
        total_segments = max(1, (num_words + words_per_line - 1) // words_per_line)
        segment_duration = duration / total_segments
        segments = []
        for i in range(total_segments):
            start = i * segment_duration
            end = min((i + 1) * segment_duration, duration)
            segments.append((start, end))
        return segments

    def generate_viral_captions(
        self,
        prompt: str,
        duration: float,
        style_type: str = "trending",
        fps: int = 30,
    ) -> List[CaptionLine]:
        if style_type == "trending":
            self.style = CaptionStyle(
                font_size=52,
                font_color=(255, 255, 255),
                stroke_color=(0, 0, 0),
                stroke_width=3,
                background_opacity=0.3,
                animation="slide_up",
                word_by_word=True,
                highlight_color=(255, 215, 0),
            )
        elif style_type == "minimal":
            self.style = CaptionStyle(
                font_size=40,
                font_color=(255, 255, 255),
                stroke_color=(0, 0, 0),
                stroke_width=1,
                background_opacity=0.0,
                animation="fade",
                word_by_word=False,
            )
        elif style_type == "cinematic":
            self.style = CaptionStyle(
                font_size=44,
                font_color=(255, 255, 255),
                stroke_color=(0, 0, 0),
                stroke_width=2,
                background_opacity=0.4,
                animation="typewriter",
                word_by_word=True,
            )
        elif style_type == "bold":
            self.style = CaptionStyle(
                font_size=64,
                font_color=(255, 255, 255),
                stroke_color=(0, 0, 0),
                stroke_width=4,
                background_opacity=0.5,
                animation="bounce",
                word_by_word=True,
                highlight_color=(255, 100, 100),
            )

        return self.generate_captions_from_prompt(prompt, duration, fps)

    def get_style_config(self, caption_lines: List[CaptionLine], frame_width: int, frame_height: int) -> Dict:
        config = {
            "lines": [],
            "font_size": self.style.font_size,
            "font_color": self.style.font_color,
            "stroke_color": self.style.stroke_color,
            "stroke_width": self.style.stroke_width,
            "background_opacity": self.style.background_opacity,
            "background_color": self.style.background_color,
            "animation": self.style.animation,
            "word_by_word": self.style.word_by_word,
            "highlight_color": self.style.highlight_color,
            "position_y": frame_height - 100 if self.style.position == "bottom" else 60,
        }

        for line in caption_lines:
            line_config = {
                "text": line.text,
                "start_frame": int(line.start_time * 30),
                "end_frame": int(line.end_time * 30),
                "words": [
                    {
                        "text": w.text,
                        "start_frame": int(w.start_time * 30),
                        "end_frame": int(w.end_time * 30),
                    }
                    for w in line.words
                ],
            }
            config["lines"].append(line_config)

        return config

    def render_caption_frame(
        self,
        frame: np.ndarray,
        caption_lines: List[CaptionLine],
        current_time: float,
    ) -> np.ndarray:
        result = frame.copy()
        h, w = frame.shape[:2]

        active_lines = []
        for line in caption_lines:
            if line.start_time <= current_time <= line.end_time:
                active_lines.append(line)

        if not active_lines:
            return result

        from PIL import Image, ImageDraw, ImageFont
        pil_img = Image.fromarray(result)
        draw = ImageDraw.Draw(pil_img)

        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", self.style.font_size)
            bold_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", self.style.font_size + 4)
        except (IOError, OSError):
            font = ImageFont.load_default()
            bold_font = font

        line_height = self.style.font_size + 10
        start_y = h - 100 - (len(active_lines) - 1) * line_height

        for i, line in enumerate(active_lines):
            y = start_y + i * line_height
            text = line.text

            if self.style.background_opacity > 0:
                bbox = draw.textbbox((0, 0), text, font=font)
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]
                bg_x1 = (w - text_w) // 2 - 10
                bg_y1 = y - 5
                bg_x2 = (w + text_w) // 2 + 10
                bg_y2 = y + text_h + 5
                bg_color = tuple(int(c * self.style.background_opacity) for c in self.style.background_color) + (128,)
                draw.rectangle([bg_x1, bg_y1, bg_x2, bg_y2], fill=bg_color)

            line_progress = (current_time - line.start_time) / (line.end_time - line.start_time)

            if self.style.word_by_word:
                x = (w - draw.textbbox((0, 0), text, font=font)[2]) // 2
                for word in line.words:
                    word_progress = (current_time - word.start_time) / (word.end_time - word.start_time)
                    word_alpha = min(1.0, word_progress * 3)

                    if word_alpha > 0:
                        word_color = self.style.highlight_color if (
                            self.style.highlight_color and word_progress > 0 and word_progress < 0.3
                        ) else self.style.font_color
                        draw.text((x, y), word.text, fill=word_color, font=font)
                        x += draw.textbbox((0, 0), word.text + " ", font=font)[2]
            else:
                alpha = min(1.0, line_progress * 3)
                color = tuple(int(c * alpha) for c in self.style.font_color)
                bbox = draw.textbbox((0, 0), text, font=font)
                text_w = bbox[2] - bbox[0]
                x = (w - text_w) // 2
                draw.text((x, y), text, fill=color, font=font)

                if self.style.stroke_width > 0:
                    stroke_color = self.style.stroke_color
                    for dx in range(-self.style.stroke_width, self.style.stroke_width + 1):
                        for dy in range(-self.style.stroke_width, self.style.stroke_width + 1):
                            if dx != 0 or dy != 0:
                                draw.text((x + dx, y + dy), text, fill=stroke_color, font=font)
                    draw.text((x, y), text, fill=color, font=font)

        return np.array(pil_img)
