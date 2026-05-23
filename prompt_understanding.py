import re
from typing import Dict, List, Optional, Tuple
from pydantic import BaseModel


class SceneDescription(BaseModel):
    subject: str
    action: str
    environment: str
    lighting: str
    camera_movement: str
    style: str
    mood: str
    composition: str
    objects: List[str]
    characters: List[Dict[str, str]]
    depth_of_field: Optional[str] = "medium"
    color_palette: List[str] = []
    time_of_day: Optional[str] = None
    weather: Optional[str] = None


class PromptUnderstandingModel:
    STYLE_KEYWORDS = {
        "cinematic": ["cinematic", "film", "movie", "hollywood", "blockbuster"],
        "anime": ["anime", "manga", "japanese animation", "cartoon"],
        "realistic": ["realistic", "photorealistic", "real", "photograph", "photo"],
        "3d_animated": ["3d", "pixar", "dreamworks", "cgi", "rendered"],
        "pixel_art": ["pixel", "8-bit", "16-bit", "retro"],
        "oil_painting": ["oil painting", "painting", "canvas", "artistic"],
        "sketch": ["sketch", "drawing", "pencil", "line art"],
        "cyberpunk": ["cyberpunk", "neon", "futuristic", "dystopian"],
        "fantasy": ["fantasy", "magical", "medieval", "dragon"],
        "noir": ["noir", "black and white", "dark", "shadow"],
    }

    CAMERA_KEYWORDS = {
        "dolly_zoom": ["dolly zoom", "vertigo effect"],
        "tracking": ["tracking", "follow", "dolly"],
        "panning": ["pan", "panning", "pan left", "pan right"],
        "tilting": ["tilt", "tilting", "tilt up", "tilt down"],
        "crane_shot": ["crane", "boom", "aerial", "bird eye"],
        "handheld": ["handheld", "shaky", "documentary style"],
        "steadycam": ["steady", "smooth", "glide"],
        "close_up": ["close up", "close-up", "macro"],
        "wide_shot": ["wide shot", "wide", "establishing", "landscape"],
        "over_the_shoulder": ["over the shoulder", "ots"],
    }

    LIGHTING_KEYWORDS = {
        "golden_hour": ["golden hour", "sunset", "sunrise", "warm light"],
        "blue_hour": ["blue hour", "twilight", "dusk", "dawn"],
        "dramatic": ["dramatic", "hard light", "chiaroscuro", "contrast"],
        "soft": ["soft", "diffuse", "overcast", "softbox"],
        "neon": ["neon", "neon light", "led", "fluorescent"],
        "candlelight": ["candle", "warm", "firelight", "cozy"],
        "studio": ["studio", "key light", "fill light", "three-point"],
        "natural": ["natural light", "daylight", "sunlight", "window light"],
        "moody": ["moody", "dark", "shadow", "low key"],
        "backlit": ["backlit", "silhouette", "rim light", "back light"],
    }

    def __init__(self):
        self.emotion_keywords = {
            "joy": ["happy", "joyful", "smiling", "laughing", "delighted", "ecstatic", "cheerful"],
            "sadness": ["sad", "crying", "depressed", "melancholy", "sorrowful", "gloomy"],
            "anger": ["angry", "furious", "enraged", "frustrated", "irritated", "hostile"],
            "fear": ["scared", "frightened", "terrified", "anxious", "nervous", "panicked"],
            "surprise": ["surprised", "shocked", "astonished", "amazed", "stunned"],
            "disgust": ["disgusted", "revolted", "repulsed", "sickened"],
            "neutral": ["neutral", "calm", "serene", "peaceful", "composed", "relaxed"],
            "love": ["love", "romantic", "affectionate", "tender", "passionate", "caring"],
            "excitement": ["excited", "eager", "enthusiastic", "thrilled", "pumped"],
            "mystery": ["mysterious", "suspenseful", "intriguing", "enigmatic", "curious"],
        }

    def parse_prompt(self, prompt: str) -> SceneDescription:
        prompt_lower = prompt.lower()

        style = self._detect_style(prompt_lower)
        camera_movement = self._detect_camera_movement(prompt_lower)
        lighting = self._detect_lighting(prompt_lower)
        mood = self._detect_emotion(prompt_lower)
        environment = self._extract_environment(prompt)
        subject = self._extract_subject(prompt)
        action = self._extract_action(prompt)
        composition = self._detect_composition(prompt_lower)
        characters = self._extract_characters(prompt)
        objects = self._extract_objects(prompt)
        color_palette = self._extract_colors(prompt_lower)
        time_of_day = self._detect_time_of_day(prompt_lower)
        weather = self._detect_weather(prompt_lower)
        depth_of_field = self._detect_depth(prompt_lower)

        return SceneDescription(
            subject=subject,
            action=action,
            environment=environment,
            lighting=lighting,
            camera_movement=camera_movement,
            style=style,
            mood=mood,
            composition=composition,
            objects=objects,
            characters=characters,
            depth_of_field=depth_of_field,
            color_palette=color_palette,
            time_of_day=time_of_day,
            weather=weather,
        )

    def _detect_style(self, text: str) -> str:
        scores = {}
        for style, keywords in self.STYLE_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[style] = score
        if scores:
            return max(scores, key=scores.get)
        return "cinematic"

    def _detect_camera_movement(self, text: str) -> str:
        scores = {}
        for cam, keywords in self.CAMERA_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[cam] = score
        if scores:
            return max(scores, key=scores.get)
        return "steadycam"

    def _detect_lighting(self, text: str) -> str:
        scores = {}
        for light, keywords in self.LIGHTING_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[light] = score
        if scores:
            return max(scores, key=scores.get)
        return "natural"

    def _detect_emotion(self, text: str) -> str:
        scores = {}
        for emotion, keywords in self.emotion_keywords.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[emotion] = score
        if scores:
            return max(scores, key=scores.get)
        return "neutral"

    def _extract_environment(self, text: str) -> str:
        env_patterns = [
            r"(?:in|at|inside|outside)\s+(?:a\s+|an\s+|the\s+)?([\w\s]+?)(?:,|\.|with|and|where|during)",
            r"(?:setting|environment|scene|background|location)\s+(?:is\s+)?(?:a\s+|an\s+|the\s+)?([\w\s]+?)(?:,|\.|with|and|where)",
            r"(?:forest|beach|city|mountain|room|street|garden|ocean|desert|space|castle|island|laboratory|office|house|temple|market|airport|station|bridge|park|school|hospital|factory|studio|stage|cave|volcano|waterfall|river|lake|field|meadow|valley|cliff|village|town)",
        ]
        text_lower = text.lower()
        for pattern in env_patterns:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(0).strip()
        return "generic environment"

    def _extract_subject(self, text: str) -> str:
        subject_patterns = [
            r"(?:a|an|the)\s+([\w\s]+?)(?:\s+is|\s+are|\s+was|\s+were|\s+standing|\s+sitting|\s+walking|\s+running|\s+flying|\s+swimming|\s+dancing|,|\.)",
            r"(?:portrait|photo|shot|picture|video|clip|scene|view)\s+(?:of\s+)?(?:a|an|the)\s+([\w\s]+?)(?:,|\.|in|with|at)",
        ]
        text_clean = re.sub(r'\s+', ' ', text)
        for pattern in subject_patterns:
            match = re.search(pattern, text_clean)
            if match:
                return match.group(1).strip()
        return "subject"

    def _extract_action(self, text: str) -> str:
        action_patterns = [
            r"(?:is|are|was|were)\s+(\w+(?:ing\s+\w+(?:\s+\w+)?)?)",
            r"(\w+ing)\s+(?:through|across|along|toward|away|around|over|under|in|out|up|down)",
        ]
        text_clean = re.sub(r'\s+', ' ', text)
        for pattern in action_patterns:
            match = re.search(pattern, text_clean)
            if match:
                action = match.group(1).strip()
                if action.endswith('ing'):
                    return action
        for verb in ["walking", "running", "flying", "swimming", "dancing", "sitting", "standing", "jumping", "driving", "fighting", "talking", "eating", "sleeping", "reading", "painting", "singing", "playing"]:
            if verb in text.lower():
                return verb
        return "standing"

    def _detect_composition(self, text: str) -> str:
        comp_patterns = {
            "rule_of_thirds": ["rule of thirds", "thirds"],
            "centered": ["centered", "center", "symmetrical", "symmetry"],
            "leading_lines": ["leading lines", "leading line"],
            "framing": ["framed", "frame", "framing"],
            "shallow_dof": ["bokeh", "shallow depth", "blurred background"],
            "deep_focus": ["deep focus", "hyperfocal", "everything in focus"],
            "golden_ratio": ["golden ratio", "fibonacci"],
            "negative_space": ["negative space", "empty space"],
            "pattern": ["pattern", "repetition", "texture"],
        }
        for comp, keywords in comp_patterns.items():
            if any(kw in text for kw in keywords):
                return comp
        return "rule_of_thirds"

    def _extract_characters(self, text: str) -> List[Dict[str, str]]:
        characters = []
        char_patterns = [
            r"(?:a|an|the)\s+(\w+\s+man|\w+\s+woman|\w+\s+boy|\w+\s+girl|\w+\s+person|man|woman|boy|girl|child|baby|soldier|knight|wizard|elf|dwarf|robot|alien|monster|angel|demon|fairy|princess|prince|king|queen)",
        ]
        for pattern in char_patterns:
            matches = re.findall(pattern, text.lower())
            for match in matches:
                description = match.strip()
                emotion = self._detect_emotion(description)
                characters.append({
                    "description": description,
                    "emotion": emotion,
                    "position": "center" if len(characters) == 0 else f"position_{len(characters)}",
                })
        return characters

    def _extract_objects(self, text: str) -> List[str]:
        common_objects = [
            "sword", "shield", "book", "phone", "computer", "car", "bicycle",
            "chair", "table", "lamp", "camera", "guitar", "microphone", "crown",
            "wand", "staff", "arrow", "bow", "gun", "knife", "bottle", "glass",
            "flower", "tree", "rock", "crystal", "gem", "coin", "key", "map",
            "compass", "clock", "mirror", "window", "door", "bridge", "boat",
            "ship", "plane", "train", "horse", "dragon", "bird", "cat", "dog",
            "ball", "cup", "plate", "bowl", "candle", "torch", "lantern",
        ]
        found = []
        text_lower = text.lower()
        for obj in common_objects:
            if obj in text_lower and obj not in found:
                found.append(obj)
        return found

    def _extract_colors(self, text: str) -> List[str]:
        colors = ["red", "blue", "green", "yellow", "purple", "orange", "pink",
                   "black", "white", "gray", "brown", "gold", "silver", "teal",
                   "cyan", "magenta", "violet", "indigo", "turquoise", "coral"]
        found = []
        for color in colors:
            if color in text:
                found.append(color)
        return found

    def _detect_time_of_day(self, text: str) -> str:
        time_patterns = {
            "sunrise": ["sunrise", "dawn", "early morning"],
            "morning": ["morning", "breakfast time"],
            "noon": ["noon", "midday", "afternoon"],
            "sunset": ["sunset", "dusk", "evening", "golden hour"],
            "night": ["night", "midnight", "dark", "evening", "moonlight"],
            "blue_hour": ["blue hour", "twilight"],
        }
        for time, keywords in time_patterns.items():
            if any(kw in text for kw in keywords):
                return time
        return "daytime"

    def _detect_weather(self, text: str) -> str:
        weather_patterns = {
            "sunny": ["sunny", "clear", "bright", "sunshine"],
            "cloudy": ["cloudy", "overcast", "gray", "gloomy"],
            "rainy": ["rain", "rainy", "raining", "downpour", "storm"],
            "snowy": ["snow", "snowy", "snowing", "blizzard", "winter"],
            "foggy": ["fog", "foggy", "mist", "misty", "smoke", "smoky"],
            "windy": ["wind", "windy", "gusty", "blowing"],
            "stormy": ["storm", "stormy", "thunder", "lightning", "hurricane"],
        }
        for weather, keywords in weather_patterns.items():
            if any(kw in text for kw in keywords):
                return weather
        return "clear"

    def _detect_depth(self, text: str) -> str:
        if any(kw in text for kw in ["shallow depth", "bokeh", "blurred background", "close-up"]):
            return "shallow"
        if any(kw in text for kw in ["deep focus", "hyperfocal", "everything in focus", "wide shot"]):
            return "deep"
        return "medium"

    def generate_enhanced_prompt(self, scene: SceneDescription) -> str:
        parts = []
        parts.append(f"A {scene.style} shot of {scene.subject}")

        if scene.action != "standing":
            parts.append(scene.action)

        parts.append(f"in {scene.environment}")

        if scene.lighting != "natural":
            parts.append(f"with {scene.lighting} lighting")

        if scene.time_of_day:
            parts.append(f"during {scene.time_of_day}")

        if scene.weather and scene.weather != "clear":
            parts.append(f"in {scene.weather} weather")

        parts.append(f"({scene.camera_movement} camera movement)")

        enhanced = ", ".join(parts)
        return f"cinematic {enhanced}, {scene.mood} mood, high quality, 4K, detailed"
