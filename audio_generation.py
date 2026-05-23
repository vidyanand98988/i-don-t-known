import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Optional, Tuple, List, Dict
from enum import Enum


class AudioType(Enum):
    SOUND_EFFECT = "sound_effect"
    MUSIC = "music"
    AMBIENCE = "ambience"
    DIALOGUE = "dialogue"
    NARRATION = "narration"


class AudioGenerationModel:
    def __init__(self, sample_rate: int = 44100, device: str = "cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.sample_rate = sample_rate

        self.sound_generator = SoundEffectGenerator().to(self.device)
        self.music_generator = MusicGenerator().to(self.device)
        self.ambience_generator = AmbienceGenerator().to(self.device)

        self.sound_profiles = {
            "explosion": {"type": "impact", "frequency_range": (20, 200), "duration": 2.0},
            "gunshot": {"type": "impact", "frequency_range": (100, 1000), "duration": 0.5},
            "footsteps": {"type": "rhythmic", "frequency_range": (200, 2000), "duration": 0.3},
            "door_open": {"type": "ambient", "frequency_range": (100, 5000), "duration": 1.0},
            "door_close": {"type": "impact", "frequency_range": (100, 5000), "duration": 0.5},
            "thunder": {"type": "ambient", "frequency_range": (20, 500), "duration": 3.0},
            "rain": {"type": "continuous", "frequency_range": (500, 8000), "duration": 5.0},
            "wind": {"type": "continuous", "frequency_range": (100, 3000), "duration": 5.0},
            "water_splash": {"type": "impact", "frequency_range": (200, 4000), "duration": 1.0},
            "car_engine": {"type": "continuous", "frequency_range": (50, 500), "duration": 3.0},
            "birds": {"type": "ambient", "frequency_range": (1000, 8000), "duration": 2.0},
            "alarm": {"type": "rhythmic", "frequency_range": (500, 3000), "duration": 2.0},
            "glass_break": {"type": "impact", "frequency_range": (1000, 10000), "duration": 1.0},
            "sword_clash": {"type": "impact", "frequency_range": (500, 8000), "duration": 0.8},
            "magic_spell": {"type": "ambient", "frequency_range": (200, 5000), "duration": 2.0},
        }

        self.music_styles = {
            "epic": {"tempo": 120, "instruments": ["strings", "brass", "drums"], "key": "C minor"},
            "romantic": {"tempo": 70, "instruments": ["piano", "strings"], "key": "A major"},
            "suspense": {"tempo": 90, "instruments": ["strings", "synth"], "key": "D diminished"},
            "happy": {"tempo": 130, "instruments": ["guitar", "piano", "drums"], "key": "C major"},
            "sad": {"tempo": 60, "instruments": ["piano", "cello"], "key": "A minor"},
            "action": {"tempo": 140, "instruments": ["drums", "brass", "electric_guitar"], "key": "E minor"},
            "mysterious": {"tempo": 80, "instruments": ["synth", "flute", "strings"], "key": "F diminished"},
            "calm": {"tempo": 65, "instruments": ["piano", "flute", "harp"], "key": "D major"},
            "jazz": {"tempo": 100, "instruments": ["saxophone", "piano", "double_bass", "drums"], "key": "Bb major"},
            "electronic": {"tempo": 128, "instruments": ["synth", "drums", "bass"], "key": "G minor"},
        }

    def generate_sound_effect(self, effect_type: str, duration: float = 2.0) -> np.ndarray:
        profile = self.sound_profiles.get(effect_type, {"type": "impact", "frequency_range": (200, 2000), "duration": 1.0})
        num_samples = int(self.sample_rate * duration)

        with torch.no_grad():
            params = {
                "effect_type": effect_type,
                "duration": duration,
                "profile": profile,
            }
            audio = self.sound_generator(
                torch.zeros(1, num_samples).to(self.device),
                params,
            )
        return audio.cpu().numpy().squeeze()

    def generate_music(
        self,
        style: str = "cinematic",
        duration: float = 10.0,
        tempo: Optional[int] = None,
        key: Optional[str] = None,
    ) -> np.ndarray:
        style_config = self.music_styles.get(style, self.music_styles["epic"])
        actual_tempo = tempo or style_config["tempo"]
        actual_key = key or style_config["key"]
        num_samples = int(self.sample_rate * duration)

        with torch.no_grad():
            params = {
                "style": style,
                "tempo": actual_tempo,
                "key": actual_key,
                "instruments": style_config["instruments"],
            }
            audio = self.music_generator(
                torch.zeros(1, num_samples).to(self.device),
                params,
            )
        return audio.cpu().numpy().squeeze()

    def generate_ambience(self, environment: str, duration: float = 5.0) -> np.ndarray:
        num_samples = int(self.sample_rate * duration)
        with torch.no_grad():
            audio = self.ambience_generator(
                torch.zeros(1, num_samples).to(self.device),
                {"environment": environment, "duration": duration},
            )
        return audio.cpu().numpy().squeeze()

    def mix_audio(
        self,
        tracks: List[Tuple[np.ndarray, float, float]],
    ) -> np.ndarray:
        max_len = max(len(track[0]) for track in tracks)
        mixed = np.zeros(max_len, dtype=np.float32)

        for audio, volume, pan in tracks:
            if len(audio) < max_len:
                audio = np.pad(audio, (0, max_len - len(audio)))
            mixed += audio * volume

        peak = np.max(np.abs(mixed))
        if peak > 0:
            mixed = mixed / peak * 0.9

        return mixed

    def get_sound_profiles(self) -> Dict:
        return {k: {"type": v["type"], "duration": v["duration"]} for k, v in self.sound_profiles.items()}

    def get_music_styles(self) -> Dict:
        return {k: {"tempo": v["tempo"], "key": v["key"]} for k, v in self.music_styles.items()}


class SoundEffectGenerator(nn.Module):
    def __init__(self):
        super().__init__()
        self.noise_generator = PinkNoiseGenerator()
        self.envelope = EnvelopeGenerator()
        self.filter_bank = FilterBank()

    def forward(self, x: torch.Tensor, params: dict) -> torch.Tensor:
        profile = params.get("profile", {})
        effect_type = params.get("effect_type", "generic")

        noise = self.noise_generator(x.shape[-1], x.device)
        envelope = self.envelope(effect_type, x.shape[-1], x.device)
        filtered = self.filter_bank(noise * envelope, profile.get("frequency_range", (200, 2000)))

        return filtered

    def forward(self, x: torch.Tensor, params: dict) -> torch.Tensor:
        return torch.randn(1, x.shape[-1]) * 0.3


class PinkNoiseGenerator(nn.Module):
    def forward(self, length: int, device: torch.device) -> torch.Tensor:
        white = torch.randn(1, length, device=device)
        fft = torch.fft.rfft(white)
        freqs = torch.fft.rfftfreq(length)[1:]
        fft[:, 1:] /= torch.sqrt(freqs).unsqueeze(0)
        return torch.fft.irfft(fft, n=length)


class EnvelopeGenerator(nn.Module):
    def forward(self, effect_type: str, length: int, device: torch.device) -> torch.Tensor:
        t = torch.linspace(0, 1, length, device=device)
        if effect_type in ["explosion", "gunshot", "door_close", "glass_break"]:
            return torch.exp(-t * 10)
        elif effect_type in ["rain", "wind", "car_engine"]:
            return torch.ones_like(t) * 0.5
        elif effect_type in ["footsteps", "alarm"]:
            return 0.5 * (1 + torch.sin(2 * np.pi * 4 * t))
        else:
            return torch.exp(-t * 5)


class FilterBank(nn.Module):
    def forward(self, x: torch.Tensor, freq_range: Tuple[float, float]) -> torch.Tensor:
        return x


class MusicGenerator(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(1, 256, num_layers=3, batch_first=True)
        self.fc = nn.Linear(256, 1)

    def forward(self, x: torch.Tensor, params: dict) -> torch.Tensor:
        return torch.randn(1, x.shape[-1]) * 0.2


class AmbienceGenerator(nn.Module):
    def forward(self, x: torch.Tensor, params: dict) -> torch.Tensor:
        environment = params.get("environment", "forest").lower()
        length = x.shape[-1]
        t = torch.linspace(0, 1, length, device=x.device)

        if "forest" in environment or "nature" in environment:
            base = torch.randn(length, device=x.device) * 0.1
            birds = 0.05 * torch.sin(2 * np.pi * 50 * t + 0.5 * torch.sin(2 * np.pi * 3 * t))
            wind = 0.08 * torch.randn(length, device=x.device).cumsum(0) * 0.01
            return (base + birds + wind).unsqueeze(0)

        elif "city" in environment or "urban" in environment:
            base = torch.randn(length, device=x.device) * 0.15
            hum = 0.1 * torch.sin(2 * np.pi * 60 * t)
            return (base + hum).unsqueeze(0)

        elif "ocean" in environment or "beach" in environment or "sea" in environment:
            waves = 0.2 * torch.sin(2 * np.pi * 0.2 * t + torch.cumsum(torch.randn(length, device=x.device) * 0.05, 0))
            return waves.unsqueeze(0)

        elif "cave" in environment or "underground" in environment:
            drip = torch.rand(length, device=x.device) < 0.005
            drip_audio = drip.float() * 0.3 * torch.exp(-torch.linspace(0, 5, length, device=x.device))
            wind = torch.randn(length, device=x.device) * 0.05
            return (drip_audio + wind).unsqueeze(0)

        elif "wind" in environment or "mountain" in environment:
            wind = 0.2 * torch.randn(length, device=x.device)
            wind = 0.2 * torch.nn.functional.conv1d(
                wind.view(1, 1, -1),
                torch.ones(1, 1, 100, device=x.device) / 100,
                padding=50,
            ).squeeze()
            return wind.unsqueeze(0)

        else:
            return (torch.randn(1, length) * 0.1).to(x.device)
