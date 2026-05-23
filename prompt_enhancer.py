from typing import Dict, List, Optional
import re


PROMPT_TEMPLATES = {
    "amazon_product": {
        "prefix": "Amazon product advertisement for",
        "suffix": "white background, studio lighting, professional product photography, 8K, sharp focus, clean composition, e-commerce style",
        "keywords": ["product", "amazon", "ecommerce", "retail"],
    },
    "perfume": {
        "prefix": "Luxury perfume commercial for",
        "suffix": "golden hour lighting, warm tones, elegant, sensual, dreamy atmosphere, bokeh, crystal reflections, slow motion, cinematic",
        "keywords": ["perfume", "fragrance", "scent", "cologne"],
    },
    "cosmetic": {
        "prefix": "Premium cosmetic advertisement for",
        "suffix": "bright natural lighting, glowing skin, fresh look, dewy finish, beauty shot, macro details, soft colors, radiant",
        "keywords": ["cosmetic", "makeup", "beauty", "skincare", "cream"],
    },
    "tech_launch": {
        "prefix": "Technology product launch video for",
        "suffix": "cool blue tones, sleek metallic surfaces, futuristic, neon accents, clean lines, UI elements, innovation, premium tech",
        "keywords": ["tech", "technology", "gadget", "smartphone", "laptop", "device", "innovation"],
    },
    "luxury_brand": {
        "prefix": "Ultra-luxury brand film for",
        "suffix": "dramatic chiaroscuro lighting, gold accents, opulent, sophisticated, timeless elegance, rich textures, prestige atmosphere",
        "keywords": ["luxury", "premium", "elegant", "designer", "high-end", "exclusive"],
    },
}


class PromptEnhancer:
    def __init__(self):
        self.templates = PROMPT_TEMPLATES

    def detect_category(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        scores = {}
        for category, template in self.templates.items():
            score = sum(2 for kw in template["keywords"] if kw in prompt_lower)
            if score > 0:
                scores[category] = score

        product_indicators = ["product", "commercial", "ad", "advertisement", "showcase", "launch", "reveal"]
        ad_score = sum(1 for w in product_indicators if w in prompt_lower)
        if ad_score >= 2:
            scores["amazon_product"] = scores.get("amazon_product", 0) + ad_score

        if scores:
            return max(scores, key=scores.get)
        return "luxury_brand"

    def enhance(self, prompt: str, product_name: str = "", brand_name: str = "",
                category: Optional[str] = None) -> str:
        if not category:
            category = self.detect_category(prompt)

        template = self.templates.get(category, self.templates["luxury_brand"])
        name = product_name or prompt.split(",")[0].strip()

        enhanced = f"{template['prefix']} {name}"
        enhanced += f". {prompt}"
        enhanced += f", {template['suffix']}"

        if brand_name:
            enhanced += f", {brand_name} branding, logo"

        return enhanced

    def generate_variations(self, prompt: str, count: int = 3) -> List[str]:
        variations = []
        lighting_options = ["dramatic", "golden hour", "studio", "natural", "neon"]
        camera_options = ["orbit", "dolly zoom", "tracking", "macro", "crane up"]

        for i in range(count):
            lighting = lighting_options[i % len(lighting_options)]
            camera = camera_options[(i * 2) % len(camera_options)]
            var = f"{prompt}, {lighting} lighting, {camera} camera movement"
            if i == 0:
                var += ", slow motion, cinematic"
            elif i == 1:
                var += ", hyper-realistic, 8K"
            else:
                var += ", premium quality, high-end"
            variations.append(var)

        return variations

    def extract_key_elements(self, prompt: str) -> Dict:
        elements = {
            "product": "",
            "brand": "",
            "action": "",
            "environment": "",
            "mood": "",
            "colors": [],
        }

        brand_match = re.search(r'(?:by|from|brand|by)\s+([A-Z][a-zA-Z0-9\s]+?)(?:\s+-\s+|\s+is\s+|,|\.)', prompt)
        if brand_match:
            elements["brand"] = brand_match.group(1).strip()

        mood_words = ["luxurious", "elegant", "dramatic", "romantic", "mysterious",
                      "sophisticated", "modern", "futuristic", "vintage", "playful"]
        for word in mood_words:
            if word in prompt.lower():
                elements["mood"] = word
                break

        colors = ["gold", "black", "white", "silver", "rose gold", "blue", "red",
                  "purple", "pink", "teal", "copper", "bronze"]
        for color in colors:
            if color in prompt.lower():
                elements["colors"].append(color)

        return elements

    def get_commercial_shot_list(self, prompt: str, num_shots: int = 5) -> List[str]:
        category = self.detect_category(prompt)
        shots = []

        shot_types = {
            "amazon_product": [
                f"Wide shot: Product centered on clean background",
                f"Medium shot: Product angled 45 degrees",
                f"Close-up: Product texture and material details",
                f"Macro: Product features extreme close-up",
                f"Hero shot: Product final reveal with branding",
            ],
            "perfume": [
                f"Wide shot: Bottle in misty atmospheric setting",
                f"Medium shot: Bottle catching golden light",
                f"Close-up: Liquid swirling inside crystal bottle",
                f"Macro: Spray mist droplets in slow motion",
                f"Hero shot: Bottle with golden halo effect",
            ],
            "luxury_brand": [
                f"Wide shot: Product in opulent environment",
                f"Medium shot: Elegant product rotation",
                f"Close-up: Premium material craftsmanship",
                f"Macro: Gold reflections and sparkle details",
                f"Hero shot: Dramatic brand logo reveal",
            ],
            "tech_launch": [
                f"Wide shot: Sleek product silhouette emerging from dark",
                f"Medium shot: Product rotating with UI overlay",
                f"Close-up: Premium material and build quality",
                f"Macro: Screen details and pixel-level quality",
                f"Hero shot: Product with futuristic light effects",
            ],
            "cosmetic": [
                f"Wide shot: Product in pristine beauty setting",
                f"Medium shot: Product texture and consistency",
                f"Close-up: Application with visible transformation",
                f"Macro: Skin texture with product visible",
                f"Hero shot: Final glowing results with brand",
            ],
        }

        default_shots = shot_types.get(category, shot_types["luxury_brand"])
        for i in range(min(num_shots, len(default_shots))):
            shots.append(f"{default_shots[i]}, {prompt}")

        return shots


prompt_enhancer = PromptEnhancer()
