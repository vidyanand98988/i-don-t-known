from typing import Dict, Optional, List
from dataclasses import dataclass
import time


PLANS = {
    "free": {
        "name": "Free",
        "price_monthly": 0,
        "price_yearly": 0,
        "credits_per_month": 10,
        "max_resolution": "720p",
        "max_duration_s": 15,
        "max_renders_per_day": 5,
        "team_members": 1,
        "storage_gb": 1,
        "api_access": False,
        "priority_queue": False,
        "voiceover": False,
        "subtitles": False,
        "custom_branding": False,
        "white_label": False,
        "features": [
            "10 credits/month",
            "720p export",
            "15-second max duration",
            "5 renders/day",
            "Basic video styles",
            "Community support",
        ],
    },
    "pro": {
        "name": "Pro",
        "price_monthly": 29,
        "price_yearly": 290,
        "credits_per_month": 200,
        "max_resolution": "4K",
        "max_duration_s": 60,
        "max_renders_per_day": 50,
        "team_members": 5,
        "storage_gb": 20,
        "api_access": True,
        "priority_queue": True,
        "voiceover": True,
        "subtitles": True,
        "custom_branding": True,
        "white_label": False,
        "features": [
            "200 credits/month",
            "4K export (3840x2160)",
            "60-second max duration",
            "50 renders/day",
            "All styles + viral templates",
            "REST API access (1000 req/day)",
            "Priority GPU queue",
            "5 team members",
            "AI voiceover (5 voices)",
            "AI subtitles",
            "Custom branding",
            "Email support",
        ],
    },
    "enterprise": {
        "name": "Enterprise",
        "price_monthly": 199,
        "price_yearly": 1990,
        "credits_per_month": 2000,
        "max_resolution": "8K",
        "max_duration_s": 300,
        "max_renders_per_day": 500,
        "team_members": 50,
        "storage_gb": 200,
        "api_access": True,
        "priority_queue": True,
        "voiceover": True,
        "subtitles": True,
        "custom_branding": True,
        "white_label": True,
        "features": [
            "2000 credits/month",
            "8K export (7680x4320)",
            "5-minute max duration",
            "500 renders/day",
            "All styles + custom templates",
            "Unlimited API access",
            "Dedicated GPU queue",
            "50 team members",
            "AI voiceover (8 voices)",
            "AI subtitles + translation",
            "Custom branding + white-label",
            "On-premise deployment option",
            "SLA guarantee (99.9%)",
            "Dedicated account manager",
            "Priority support (24/7)",
        ],
    },
}


class SubscriptionManager:
    def __init__(self):
        self.plans = PLANS

    def get_plan(self, tier: str) -> Optional[Dict]:
        return self.plans.get(tier)

    def get_all_plans(self) -> Dict:
        return self.plans

    def check_feature_access(self, tier: str, feature: str) -> bool:
        plan = self.plans.get(tier)
        if not plan:
            return False
        return plan.get(feature, False)

    def get_daily_credits(self, tier: str) -> int:
        plan = self.plans.get(tier)
        if not plan:
            return 0
        return plan["credits_per_month"] // 30

    def can_render(self, tier: str, daily_count: int) -> bool:
        plan = self.plans.get(tier)
        if not plan:
            return False
        return daily_count < plan["max_renders_per_day"]

    def get_max_resolution(self, tier: str) -> str:
        plan = self.plans.get(tier)
        return plan["max_resolution"] if plan else "720p"

    def can_use_feature(self, tier: str, feature: str) -> bool:
        feature_map = {
            "api": "api_access",
            "priority": "priority_queue",
            "voiceover": "voiceover",
            "subtitles": "subtitles",
            "branding": "custom_branding",
            "whitelabel": "white_label",
            "4k": "max_resolution",
            "8k": "max_resolution",
        }
        key = feature_map.get(feature, feature)
        return self.check_feature_access(tier, key)

    def get_team_limit(self, tier: str) -> int:
        plan = self.plans.get(tier)
        return plan["team_members"] if plan else 1

    def get_storage_limit(self, tier: str) -> int:
        plan = self.plans.get(tier)
        return plan["storage_gb"] if plan else 1


subscription_manager = SubscriptionManager()
