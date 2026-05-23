import numpy as np
from typing import Optional, List, Dict
from dataclasses import dataclass
from enum import Enum


class VoiceStyle(Enum):
    NARRATOR_DEEP = "narrator_deep"
    NARRATOR_BRIGHT = "narrator_bright"
    FEMALE_ELEGANT = "female_elegant"
    MALE_AUTHORITATIVE = "male_authoritative"
    FEMALE_WARM = "female_warm"
    MALE_ENERGETIC = "male_energetic"
    WHISPER = "whisper"
    ANNOUNCER = "announcer"


@dataclass
class VoiceoverConfig:
    voice: VoiceStyle = VoiceStyle.NARRATOR_DEEP
    speed: float = 1.0
    pitch: float = 1.0
    volume: float = 0.8
    style: str = "commercial"


VOICE_PROFILES = {
    VoiceStyle.NARRATOR_DEEP: {"base_freq": 90, "formant_shift": 0.9, "vibrato": 0.02, "description": "Deep authoritative male narrator"},
    VoiceStyle.NARRATOR_BRIGHT: {"base_freq": 160, "formant_shift": 1.1, "vibrato": 0.03, "description": "Bright engaging male narrator"},
    VoiceStyle.FEMALE_ELEGANT: {"base_freq": 220, "formant_shift": 1.2, "vibrato": 0.04, "description": "Elegant sophisticated female voice"},
    VoiceStyle.MALE_AUTHORITATIVE: {"base_freq": 100, "formant_shift": 0.85, "vibrato": 0.01, "description": "Strong authoritative male voice"},
    VoiceStyle.FEMALE_WARM: {"base_freq": 200, "formant_shift": 1.15, "vibrato": 0.03, "description": "Warm friendly female voice"},
    VoiceStyle.MALE_ENERGETIC: {"base_freq": 140, "formant_shift": 1.05, "vibrato": 0.05, "description": "High-energy enthusiastic male voice"},
    VoiceStyle.WHISPER: {"base_freq": 120, "formant_shift": 0.7, "vibrato": 0.01, "description": "Soft intimate whisper"},
    VoiceStyle.ANNOUNCER: {"base_freq": 110, "formant_shift": 1.2, "vibrato": 0.06, "description": "Dramatic movie trailer announcer"},
}


class VoiceoverGenerator:
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.config = VoiceoverConfig()

    def generate_voiceover(self, text: str, duration: float,
                           voice_style: Optional[VoiceStyle] = None) -> np.ndarray:
        style = voice_style or self.config.voice
        profile = VOICE_PROFILES.get(style, VOICE_PROFILES[VoiceStyle.NARRATOR_DEEP])

        num_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, num_samples)

        base_freq = profile["base_freq"] * self.config.pitch
        formant_shift = profile["formant_shift"]
        vibrato = profile["vibrato"]

        words = text.split()
        word_duration = duration / max(len(words), 1)
        audio = np.zeros(num_samples)

        for i, word in enumerate(words):
            start_sample = int(i * word_duration * self.sample_rate)
            end_sample = int((i + 1) * word_duration * self.sample_rate)
            if end_sample > num_samples:
                end_sample = num_samples
            n = end_sample - start_sample
            if n <= 0:
                continue

            word_t = np.linspace(0, word_duration, n)

            freq_mod = 1 + vibrato * np.sin(2 * np.pi * 5 * word_t)
            carrier = np.sin(2 * np.pi * base_freq * freq_mod * word_t)

            harmonics = np.zeros(n)
            for h in range(1, 8):
                harmonic_amp = 1.0 / (h ** formant_shift)
                harmonic_freq = base_freq * h * freq_mod
                harmonics += harmonic_amp * np.sin(2 * np.pi * harmonic_freq * word_t)

            envelope = np.ones(n)
            attack = int(n * 0.02)
            release = int(n * 0.15)
            envelope[:attack] = np.linspace(0, 1, attack)
            envelope[-release:] = np.linspace(1, 0, release)

            formant_freqs = base_freq * np.array([1.0, 2.5, 4.0, 5.5, 7.0])
            formant_amps = np.array([1.0, 0.6, 0.3, 0.15, 0.08])
            formant = np.zeros(n)
            for ff, fa in zip(formant_freqs, formant_amps):
                formant += fa * np.sin(2 * np.pi * ff * word_t + np.random.uniform(0, 2 * np.pi))

            word_audio = (carrier * 0.3 + harmonics * 0.5 + formant * 0.2) * envelope

            fade = int(n * 0.05)
            if fade > 0:
                word_audio[:fade] *= np.linspace(0, 1, fade)
                word_audio[-fade:] *= np.linspace(1, 0, fade)

            audio[start_sample:end_sample] = word_audio

        audio *= self.config.volume

        noise = np.random.randn(num_samples) * 0.005
        audio += noise

        peak = np.max(np.abs(audio))
        if peak > 0:
            audio = audio / peak * 0.85

        return audio

    def generate_commercial_script(self, product_name: str, brand_name: str,
                                    tagline: str, features: List[str],
                                    commercial_type: str = "luxury") -> str:
        templates = {
            "luxury": [
                f"In a world of ordinary, there is {product_name}.",
                f"Crafted for those who demand excellence.",
                f"{', '.join(features[:3])}.",
                f"{product_name}. {tagline}",
                f"{brand_name}. Luxury redefined.",
            ],
            "perfume": [
                f"What does {tagline} smell like?",
                f"{product_name}. The essence of {features[0] if features else 'elegance'}.",
                f"Captured in a bottle. {', '.join(features[:2])}.",
                f"{product_name}. {brand_name}.",
            ],
            "tech": [
                f"Introducing {product_name}.",
                f"The future of {features[0] if features else 'innovation'} is here.",
                f"{'. '.join(features[:2])}.",
                f"{product_name}. {tagline}",
                f"{brand_name}.",
            ],
            "cosmetic": [
                f"Discover the secret to {features[0] if features else 'radiance'}.",
                f"{product_name}. {', '.join(features[:2])}.",
                f"See the difference. Feel the transformation.",
                f"{product_name}. {tagline}",
                f"{brand_name}.",
            ],
            "amazon": [
                f"Meet {product_name}.",
                f"The {features[0] if features else 'top-rated'} product you've been looking for.",
                f"{', '.join(features[:3])}.",
                f"Order {product_name} now on Amazon.",
                f"{brand_name}.",
            ],
        }

        script_lines = templates.get(commercial_type, templates["luxury"])
        return " ".join(script_lines)

    def generate_voiceover_from_prompt(self, prompt: str, product_name: str = "",
                                        brand_name: str = "", duration: float = 10.0) -> np.ndarray:
        commercial_type = "luxury"
        prompt_lower = prompt.lower()

        if any(w in prompt_lower for w in ["perfume", "fragrance", "scent"]):
            commercial_type = "perfume"
        elif any(w in prompt_lower for w in ["tech", "technology", "gadget", "app"]):
            commercial_type = "tech"
        elif any(w in prompt_lower for w in ["cosmetic", "makeup", "beauty"]):
            commercial_type = "cosmetic"
        elif any(w in prompt_lower for w in ["amazon", "product", "ecommerce"]):
            commercial_type = "amazon"

        features = [w for w in prompt.split() if len(w) > 5][:5] if prompt.split() else ["premium quality"]

        script = self.generate_commercial_script(
            product_name or "this product",
            brand_name or "",
            "Redefining excellence",
            features,
            commercial_type,
        )

        voice_style = VoiceStyle.NARRATOR_DEEP if commercial_type in ["luxury", "tech"] else VoiceStyle.FEMALE_ELEGANT
        return self.generate_voiceover(script, min(duration, 15.0), voice_style)

    def get_voice_styles(self) -> List[Dict]:
        return [
            {"id": vs.value, "name": vs.name.replace("_", " ").title(), "description": info["description"]}
            for vs, info in VOICE_PROFILES.items()
        ]
