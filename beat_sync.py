import numpy as np
from typing import List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class BeatInfo:
    timestamps: List[float] = field(default_factory=list)
    bpm: float = 120.0
    confidence: float = 0.0
    beat_frames: List[int] = field(default_factory=list)
    downbeats: List[float] = field(default_factory=list)
    onset_strength: List[float] = field(default_factory=list)
    segments: int = 4


class BeatDetector:
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate

    def detect_beats(self, audio: np.ndarray, fps: int = 30) -> BeatInfo:
        if audio is None or len(audio) == 0:
            return self._generate_synthetic_beats(len(audio) / self.sample_rate, fps)

        envelope = self._compute_envelope(audio)
        onset_strength = self._compute_onset_strength(envelope)
        bpm = self._estimate_bpm(onset_strength, self.sample_rate)
        beat_timestamps = self._compute_beats(onset_strength, bpm, len(audio) / self.sample_rate)

        beat_info = BeatInfo(
            timestamps=beat_timestamps,
            bpm=bpm,
            confidence=0.8,
            beat_frames=[int(t * fps) for t in beat_timestamps],
            onset_strength=onset_strength.tolist(),
        )

        downbeats = self._detect_downbeats(audio, bpm, beat_timestamps)
        beat_info.downbeats = downbeats

        return beat_info

    def _compute_envelope(self, audio: np.ndarray) -> np.ndarray:
        window = int(self.sample_rate * 0.05)
        envelope = np.zeros(len(audio) // window + 1)
        for i in range(len(envelope)):
            start = i * window
            end = min(start + window, len(audio))
            envelope[i] = np.sqrt(np.mean(audio[start:end] ** 2))
        return envelope

    def _compute_onset_strength(self, envelope: np.ndarray) -> np.ndarray:
        diff = np.diff(envelope)
        diff = np.maximum(diff, 0)
        window = int(len(diff) * 0.01) | 1
        if window < 3:
            window = 3
        from scipy.ndimage import uniform_filter1d
        smoothed = uniform_filter1d(diff, size=window, mode='reflect')
        return smoothed

    def _estimate_bpm(self, onset_strength: np.ndarray, sr: int, min_bpm: float = 60, max_bpm: float = 180) -> float:
        autocorr = np.correlate(onset_strength, onset_strength, mode='full')
        autocorr = autocorr[len(autocorr) // 2:]

        hop_length = int(sr * 0.05)
        min_lag = int(60.0 / max_bpm * (sr / hop_length))
        max_lag = int(60.0 / min_bpm * (sr / hop_length))

        if min_lag >= len(autocorr) or max_lag >= len(autocorr):
            return 120.0

        search = autocorr[min_lag:max_lag]
        if len(search) == 0:
            return 120.0

        peak_idx = np.argmax(search) + min_lag
        bpm = 60.0 / (peak_idx * hop_length / sr)
        return np.clip(bpm, min_bpm, max_bpm)

    def _compute_beats(self, onset_strength: np.ndarray, bpm: float, duration: float) -> List[float]:
        beat_interval = 60.0 / bpm
        num_beats = int(duration / beat_interval)
        if num_beats == 0:
            return []

        hop_length = int(self.sample_rate * 0.05)
        beats = []

        for i in range(num_beats):
            t = i * beat_interval
            idx = int(t * self.sample_rate / hop_length)
            if 0 <= idx < len(onset_strength):
                offset = np.argmax(onset_strength[max(0, idx-2):min(len(onset_strength), idx+2)])
                t_corrected = (idx - 2 + offset) * hop_length / self.sample_rate
                beats.append(t_corrected)
            else:
                beats.append(t)

        return beats

    def _detect_downbeats(self, audio: np.ndarray, bpm: float, beats: List[float]) -> List[float]:
        if len(beats) < 4:
            return beats[:1] if beats else []

        hop_length = int(self.sample_rate * 0.05)
        bar_duration = 60.0 / bpm * 4
        downbeats = [beats[0]]

        for beat in beats[1:]:
            prev_downbeat = downbeats[-1]
            if beat - prev_downbeat >= bar_duration * 0.8:
                downbeats.append(beat)

        return downbeats

    def _generate_synthetic_beats(self, duration: float, fps: int, bpm: float = 128) -> BeatInfo:
        beat_interval = 60.0 / bpm
        num_beats = int(duration / beat_interval)
        timestamps = [i * beat_interval for i in range(num_beats)]
        beat_frames = [int(t * fps) for t in timestamps]
        downbeats = [t for i, t in enumerate(timestamps) if i % 4 == 0]
        onset_strength = [0.5 + 0.5 * np.sin(i * np.pi / 2) for i in range(len(timestamps))]

        return BeatInfo(
            timestamps=timestamps,
            bpm=bpm,
            confidence=0.5,
            beat_frames=beat_frames,
            downbeats=downbeats,
            onset_strength=onset_strength,
        )


class BeatSyncEngine:
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.detector = BeatDetector(sample_rate)

    def analyze_audio(self, audio: np.ndarray, fps: int = 30) -> BeatInfo:
        return self.detector.detect_beats(audio, fps)

    def get_edit_points(
        self,
        beat_info: BeatInfo,
        fps: int = 30,
        edits_per_beat: int = 1,
        align_to_downbeats: bool = True,
    ) -> List[float]:
        points = []
        if align_to_downbeats:
            for t in beat_info.downbeats:
                points.append(t)
                for e in range(1, edits_per_beat):
                    beat_idx = beat_info.timestamps.index(t) if t in beat_info.timestamps else -1
                    if beat_idx >= 0 and beat_idx + e < len(beat_info.timestamps):
                        points.append(beat_info.timestamps[beat_idx + e])

        if len(points) < 3:
            points = beat_info.timestamps

        fps_points = []
        for t in points:
            frame = int(t * fps)
            fps_points.append(frame)

        return sorted(set(fps_points))

    def get_beat_synced_zoom_factors(
        self,
        beat_info: BeatInfo,
        num_frames: int,
        fps: int,
        zoom_intensity: float = 0.15,
    ) -> List[float]:
        factors = np.ones(num_frames)
        beat_frames = set(beat_info.beat_frames)

        for i in range(num_frames):
            if i in beat_frames:
                factors[i] = 1.0 + zoom_intensity
            elif i - 1 in beat_frames or i + 1 in beat_frames:
                factors[i] = 1.0 + zoom_intensity * 0.5

        from scipy.ndimage import gaussian_filter1d
        factors = gaussian_filter1d(factors, sigma=1.0)

        return factors.tolist()

    def get_beat_synced_music(self, bpm: float, duration: float) -> np.ndarray:
        sample_rate = self.sample_rate
        num_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, num_samples)

        beat_interval = 60.0 / bpm
        beat_phases = (t % beat_interval) / beat_interval

        kick = np.exp(-beat_phases * 10) * 1.0
        kick_freq = 60 + beat_phases * 40
        kick_wave = np.sin(2 * np.pi * kick_freq * t) * kick

        hihat = np.zeros(num_samples)
        hihat_indices = np.where(beat_phases < 0.1)[0]
        hihat[hihat_indices] = 1.0
        hihat_noise = np.random.randn(num_samples) * hihat * 0.3

        melody = 0.15 * np.sin(2 * np.pi * 440 * t * (1 + 0.1 * np.sin(2 * np.pi * 0.25 * t)))

        audio = kick_wave + hihat_noise + melody
        peak = np.max(np.abs(audio))
        if peak > 0:
            audio = audio / peak * 0.8

        return audio

    def create_transition_schedule(
        self,
        beat_info: BeatInfo,
        num_frames: int,
        fps: int,
    ) -> List[Tuple[int, str]]:
        schedule = []
        for beat_frame in beat_info.beat_frames:
            if 0 < beat_frame < num_frames:
                trans_type = np.random.choice([
                    "glitch", "zoom_blur", "whip_pan", "light_leak",
                    "rgb_split", "slide", "radial_wipe", "wave",
                ])
                schedule.append((beat_frame, trans_type))
        return schedule
