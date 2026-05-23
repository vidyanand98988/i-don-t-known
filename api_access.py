import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class RateLimit:
    max_requests: int
    window_seconds: int
    requests: Dict[str, list]  # key -> list of timestamps


RATE_LIMITS = {
    "free": RateLimit(max_requests=10, window_seconds=86400, requests={}),
    "pro": RateLimit(max_requests=1000, window_seconds=86400, requests={}),
    "enterprise": RateLimit(max_requests=100000, window_seconds=86400, requests={}),
}


class APIAccessManager:
    def __init__(self):
        self.limits = RATE_LIMITS

    def check_rate_limit(self, tier: str, client_key: str) -> Tuple[bool, int, int]:
        limit = self.limits.get(tier, self.limits["free"])
        now = time.time()
        window_start = now - limit.window_seconds

        if client_key not in limit.requests:
            limit.requests[client_key] = []

        limit.requests[client_key] = [
            t for t in limit.requests[client_key] if t > window_start
        ]

        current_count = len(limit.requests[client_key])

        if current_count >= limit.max_requests:
            retry_after = int(limit.requests[client_key][0] + limit.window_seconds - now)
            return False, current_count, max(retry_after, 0)

        limit.requests[client_key].append(now)
        remaining = limit.max_requests - current_count - 1
        return True, remaining, 0

    def validate_api_key(self, api_key: str) -> Optional[Dict]:
        from ai.database import db
        user = db.get_user_by_api_key(api_key)
        if not user:
            return None
        return {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "tier": user.subscription_tier,
            "credits": user.credits,
        }

    def get_endpoints(self) -> Dict:
        return {
            "generate": {
                "method": "POST",
                "path": "/api/v1/generate",
                "description": "Generate a video from text prompt",
                "params": ["prompt", "style", "duration"],
            },
            "commercial": {
                "method": "POST",
                "path": "/api/v1/commercial",
                "description": "Generate a product commercial",
                "params": ["product_name", "brand_name", "commercial_type"],
            },
            "status": {
                "method": "GET",
                "path": "/api/v1/status/{task_id}",
                "description": "Check task generation status",
                "params": ["task_id"],
            },
            "styles": {
                "method": "GET",
                "path": "/api/v1/styles",
                "description": "List available video styles",
                "params": [],
            },
            "voiceover": {
                "method": "POST",
                "path": "/api/v1/voiceover",
                "description": "Generate AI voiceover",
                "params": ["text", "voice_style", "duration"],
            },
            "credits": {
                "method": "GET",
                "path": "/api/v1/credits",
                "description": "Check remaining credits",
                "params": [],
            },
        }


api_manager = APIAccessManager()
