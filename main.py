import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, Depends, Header, Query, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn
import time
import json
from pathlib import Path

from ai.pipeline import VideoGenerationPipeline, GenerationConfig
from ai.viral_pipeline import ViralVideoPipeline, ViralGenerationConfig
from ai.database import db, SubscriptionPlan, SUBSCRIPTION_PLANS
from ai.auth import auth_manager
from ai.product_commercial import ProductCommercialEngine, CommercialType, CommercialConfig
from ai.prompt_enhancer import prompt_enhancer
from ai.voiceover import VoiceoverGenerator, VoiceStyle
from ai.gpu_queue import queue_manager, gpu_monitor
from ai.cloud_storage import cloud_storage
from ai.team_collab import team_collab
from ai.api_access import api_manager
from ai.subscription import subscription_manager

app = FastAPI(title="AI Video Platform", version="2.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

pipeline = VideoGenerationPipeline(device="cuda", cache_dir="./cache", output_dir="./output")
viral_pipeline = ViralVideoPipeline(device="cuda", cache_dir="./cache", output_dir="./output")
commercial_engine = ProductCommercialEngine()
voiceover_gen = VoiceoverGenerator()

security = HTTPBearer(auto_error=False)

os.makedirs("./output", exist_ok=True)
os.makedirs("./cache", exist_ok=True)
os.makedirs("./uploads", exist_ok=True)
os.makedirs("./data", exist_ok=True)


# ----- Auth Middleware -----
async def get_current_user(auth: HTTPAuthorizationCredentials = Depends(security)):
    if not auth:
        raise HTTPException(401, "Not authenticated")
    payload = auth_manager.verify_token(auth.credentials)
    if not payload:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get_user(payload["user_id"])
    if not user:
        raise HTTPException(401, "User not found")
    return user


async def get_admin_user(user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return user


# ==================== AUTH ENDPOINTS ====================

class AuthRequest(BaseModel):
    email: str
    password: str
    username: Optional[str] = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


@app.post("/api/auth/register")
async def register(req: AuthRequest):
    if not req.email or not req.password:
        raise HTTPException(400, "Email and password required")
    user = db.create_user(req.email, req.username or req.email.split("@")[0], req.password)
    if not user:
        raise HTTPException(409, "Email already registered")
    token = auth_manager.create_token(user.id, user.email, user.role, user.subscription_tier)
    return AuthResponse(access_token=token, user={
        "id": user.id, "email": user.email, "username": user.username,
        "credits": user.credits, "role": user.role, "tier": user.subscription_tier,
    })


@app.post("/api/auth/login")
async def login(req: AuthRequest):
    user = db.authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    token = auth_manager.create_token(user.id, user.email, user.role, user.subscription_tier)
    return AuthResponse(access_token=token, user={
        "id": user.id, "email": user.email, "username": user.username,
        "credits": user.credits, "role": user.role, "tier": user.subscription_tier,
    })


@app.get("/api/auth/me")
async def get_me(user=Depends(get_current_user)):
    return {
        "id": user.id, "email": user.email, "username": user.username,
        "credits": user.credits, "role": user.role, "tier": user.subscription_tier,
        "created_at": user.created_at, "team_id": user.team_id,
    }


# ==================== CREDITS ====================

@app.get("/api/credits")
async def get_credits(user=Depends(get_current_user)):
    return {"credits": user.credits, "tier": user.subscription_tier}


@app.post("/api/credits/buy")
async def buy_credits(amount: int = Query(100, ge=10), user=Depends(get_current_user)):
    cost = amount * 0.10
    db.add_credits(user.id, amount, f"Purchased {amount} credits")
    return {"credits_added": amount, "total": user.credits + amount, "cost": round(cost, 2)}


# ==================== SUBSCRIPTIONS ====================

@app.get("/api/subscriptions/plans")
async def get_plans():
    return {"plans": subscription_manager.get_all_plans()}


@app.post("/api/subscriptions/upgrade")
async def upgrade_plan(tier: str = Query(...), user=Depends(get_current_user)):
    if tier not in ["free", "pro", "enterprise"]:
        raise HTTPException(400, "Invalid tier")
    plan = subscription_manager.get_plan(tier)
    if not plan:
        raise HTTPException(404, "Plan not found")

    from ai.database import db as database
    with database._get_conn() as conn:
        conn.execute("UPDATE users SET subscription_tier = ?, subscription_expires = ? WHERE id = ?",
                     (tier, time.time() + 2592000, user.id))
        conn.execute("INSERT INTO billing_records (user_id, amount, plan, period_start, period_end) VALUES (?, ?, ?, ?, ?)",
                     (user.id, plan["price_monthly"], tier, time.time(), time.time() + 2592000))
        conn.execute("INSERT INTO credits_log (user_id, amount, reason) VALUES (?, ?, ?)",
                     (user.id, plan["credits_per_month"], f"{tier} subscription credits"))

    updated = db.get_user(user.id)
    return {"status": "upgraded", "tier": tier, "credits": updated.credits if updated else user.credits}


# ==================== COMMERCIAL GENERATOR ====================

class CommercialRequest(BaseModel):
    product_name: str
    brand_name: str
    tagline: Optional[str] = "Redefining excellence"
    commercial_type: str = "luxury_brand"
    duration: Optional[float] = 15.0
    lighting: Optional[str] = "luxury"
    camera: Optional[str] = "orbit"
    slow_motion: Optional[bool] = True
    macro_shots: Optional[bool] = True
    particle_effects: Optional[bool] = True
    voiceover: Optional[bool] = True
    background_music: Optional[str] = "epic"


@app.post("/api/commercial/generate")
async def generate_commercial(req: CommercialRequest, user=Depends(get_current_user)):
    cost = 5
    if user.credits < cost:
        raise HTTPException(402, "Insufficient credits")

    type_map = {
        "amazon": CommercialType.AMAZON_PRODUCT, "perfume": CommercialType.PERFUME,
        "cosmetic": CommercialType.COSMETIC, "tech": CommercialType.TECH_LAUNCH,
        "luxury": CommercialType.LUXURY_BRAND,
    }
    ctype = type_map.get(req.commercial_type, CommercialType.LUXURY_BRAND)

    config = CommercialConfig(
        commercial_type=ctype, product_name=req.product_name, brand_name=req.brand_name,
        tagline=req.tagline, duration=req.duration, lighting_style=req.lighting,
        camera_style=req.camera, slow_motion=req.slow_motion, macro_shots=req.macro_shots,
        particle_effects=req.particle_effects,
    )

    storyboard = commercial_engine.generate_storyboard(ctype)
    segment_prompts = commercial_engine.build_prompts(req.product_name, req.brand_name, req.tagline, ctype)
    pipeline_config = commercial_engine.generate_commercial_pipeline_config(req.product_name, req.brand_name, req.tagline, ctype)

    voiceover_audio = None
    if req.voiceover:
        voiceover_audio = voiceover_gen.generate_voiceover_from_prompt(
            req.product_name, req.product_name, req.brand_name, req.duration
        )

    task_id = db.create_task(user.id, "commercial", json.dumps({"product": req.product_name, "brand": req.brand_name}), cost, pipeline_config)
    db.deduct_credits(user.id, cost, f"Commercial: {req.product_name}")

    return {
        "task_id": task_id, "status": "queued", "credits_used": cost,
        "credits_remaining": user.credits - cost,
        "config": pipeline_config,
        "segments": [
            {"name": s.name, "duration": s.duration, "camera": s.camera_movement,
             "lighting": s.lighting, "effects": s.effects, "prompt": segment_prompts[i]}
            for i, s in enumerate(storyboard)
        ],
        "voiceover_generated": voiceover_audio is not None,
    }


@app.post("/api/commercial/prompts")
async def get_commercial_prompts(req: CommercialRequest):
    type_map = {"amazon": CommercialType.AMAZON_PRODUCT, "perfume": CommercialType.PERFUME,
                "cosmetic": CommercialType.COSMETIC, "tech": CommercialType.TECH_LAUNCH,
                "luxury": CommercialType.LUXURY_BRAND}
    ctype = type_map.get(req.commercial_type, CommercialType.LUXURY_BRAND)
    prompts = commercial_engine.build_prompts(req.product_name, req.brand_name, req.tagline, ctype)
    return {"prompts": prompts, "count": len(prompts)}


@app.get("/api/commercial/styles")
async def get_commercial_styles():
    return {"styles": [
        {"id": "luxury", "name": "Luxury Brand", "description": "Opulent high-end brand film", "icon": "💎"},
        {"id": "perfume", "name": "Perfume Ad", "description": "Sensual fragrance commercial", "icon": "🌹"},
        {"id": "cosmetic", "name": "Cosmetic", "description": "Beauty product showcase", "icon": "💄"},
        {"id": "tech", "name": "Tech Launch", "description": "Sleek product launch video", "icon": "⚡"},
        {"id": "amazon", "name": "Amazon Product", "description": "E-commerce product ad", "icon": "📦"},
    ]}


# ==================== VIDEO GENERATION ====================

class GenerateRequest(BaseModel):
    prompt: str
    style: str = "cinematic"
    fps: int = 30
    duration: float = 5.0
    resolution: str = "1080p"
    camera_movement: str = "static"
    lighting: str = "natural"
    mood: str = "neutral"
    audio_type: Optional[str] = None
    music_style: Optional[str] = None
    lip_sync: bool = False
    slow_motion: bool = False
    depth_simulation: bool = False
    object_tracking: bool = False


@app.post("/api/generate")
async def generate_video(req: GenerateRequest, user=Depends(get_current_user)):
    cost = 2
    if user.credits < cost:
        raise HTTPException(402, "Insufficient credits")

    config = GenerationConfig(
        prompt=req.prompt,
        style=req.style,
        fps=req.fps,
        duration=req.duration,
        resolution=req.resolution,
        camera_movement=req.camera_movement,
        lighting=req.lighting,
        mood=req.mood,
        audio_type=req.audio_type,
        music_style=req.music_style,
        lip_sync=req.lip_sync,
        slow_motion=req.slow_motion,
        depth_simulation=req.depth_simulation,
        object_tracking=req.object_tracking,
    )

    task_id = await pipeline.generate(config)
    db.deduct_credits(user.id, cost, f"Video generation: {req.prompt[:50]}")
    return {"task_id": task_id, "status": "queued", "credits_used": cost, "credits_remaining": user.credits - cost}


@app.get("/api/status/{task_id}")
async def get_task_status(task_id: str):
    result = pipeline.get_task_status(task_id)
    if not result:
        result = viral_pipeline.get_task_status(task_id)
    if not result:
        raise HTTPException(404, "Task not found")

    status_val = result.status.value if hasattr(result.status, 'value') else result.status
    return {
        "task_id": task_id,
        "status": status_val,
        "progress": result.progress,
        "video_url": f"/api/download/{Path(result.video_path).name}" if result.video_path else None,
        "error": result.error,
        "metrics": result.metrics,
    }


# ==================== VIRAL VIDEO GENERATION ====================

class ViralGenerateRequest(BaseModel):
    prompt: str
    style: str = "luxury_ad"
    duration: float = 15.0
    fps: int = 30
    aspect_ratio: str = "9:16"
    caption_style: str = "trending"
    hook_enabled: bool = True
    captions_enabled: bool = True
    beat_sync: bool = True
    fast_cuts: bool = True
    motion_blur: bool = True
    dynamic_zoom: bool = True
    product_highlight: bool = False


@app.post("/api/viral/generate")
async def generate_viral(req: ViralGenerateRequest, user=Depends(get_current_user)):
    cost = 3
    if user.credits < cost:
        raise HTTPException(402, "Insufficient credits")

    vconfig = ViralGenerationConfig(
        prompt=req.prompt,
        style=req.style,
        duration=req.duration,
        fps=req.fps,
        aspect_ratio=req.aspect_ratio,
        caption_style=req.caption_style,
        hook_enabled=req.hook_enabled,
        captions_enabled=req.captions_enabled,
        beat_sync=req.beat_sync,
        fast_cuts=req.fast_cuts,
        motion_blur=req.motion_blur,
        dynamic_zoom=req.dynamic_zoom,
        product_highlight=req.product_highlight,
    )

    task_id = await viral_pipeline.generate(vconfig)
    db.deduct_credits(user.id, cost, f"Viral video: {req.prompt[:50]}")
    return {"task_id": task_id, "status": "queued", "credits_used": cost, "credits_remaining": user.credits - cost}


@app.get("/api/viral/status/{task_id}")
async def get_viral_status(task_id: str):
    result = viral_pipeline.get_task_status(task_id)
    if not result:
        raise HTTPException(404, "Task not found")

    status_val = result.status.value if hasattr(result.status, 'value') else result.status
    return {
        "task_id": task_id,
        "status": status_val,
        "progress": result.progress,
        "video_url": f"/api/viral/download/{Path(result.video_path).name}" if result.video_path else None,
        "error": result.error,
        "metrics": result.metrics,
        "caption_data": result.caption_data,
    }


@app.get("/api/viral/download/{filename}")
async def download_viral_file(filename: str):
    filepath = Path(f"./output/{filename}")
    if not filepath.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(str(filepath))


# ==================== PROMPT ENHANCER ====================

class PromptEnhanceRequest(BaseModel):
    prompt: str
    product_name: Optional[str] = ""
    brand_name: Optional[str] = ""
    category: Optional[str] = None


@app.post("/api/prompt/enhance")
async def enhance_prompt(req: PromptEnhanceRequest):
    enhanced = prompt_enhancer.enhance(req.prompt, req.product_name, req.brand_name, req.category)
    variations = prompt_enhancer.generate_variations(req.prompt, 3)
    shots = prompt_enhancer.get_commercial_shot_list(req.prompt)
    category = req.category or prompt_enhancer.detect_category(req.prompt)
    return {
        "original": req.prompt,
        "enhanced": enhanced,
        "category": category,
        "variations": variations,
        "shot_list": shots,
    }


@app.post("/api/prompt/detect")
async def detect_prompt(data: Dict[str, str]):
    category = prompt_enhancer.detect_category(data.get("prompt", ""))
    elements = prompt_enhancer.extract_key_elements(data.get("prompt", ""))
    return {"category": category, "elements": elements}


# ==================== VOICEOVER ====================

class VoiceoverRequest(BaseModel):
    text: str
    voice_style: Optional[str] = "narrator_deep"
    duration: Optional[float] = 10.0
    speed: Optional[float] = 1.0
    pitch: Optional[float] = 1.0


@app.post("/api/voiceover/generate")
async def generate_voiceover(req: VoiceoverRequest, user=Depends(get_current_user)):
    if not subscription_manager.can_use_feature(user.subscription_tier, "voiceover"):
        raise HTTPException(403, "Voiceover requires Pro or Enterprise plan")

    try:
        voice_style = VoiceStyle(req.voice_style)
    except ValueError:
        voice_style = VoiceStyle.NARRATOR_DEEP

    audio = voiceover_gen.generate_voiceover(req.text, req.duration, voice_style)

    audio_path = f"./output/voiceover_{user.id}_{int(time.time())}.wav"
    import soundfile as sf
    sf.write(audio_path, audio, 44100)

    return {"audio_url": f"/api/download/{Path(audio_path).name}", "duration": req.duration,
            "voice": req.voice_style, "sample_rate": 44100}


@app.get("/api/voiceover/styles")
async def get_voice_styles():
    return {"styles": voiceover_gen.get_voice_styles()}


@app.post("/api/voiceover/commercial-script")
async def generate_commercial_script(data: Dict[str, str]):
    script = voiceover_gen.generate_commercial_script(
        data.get("product_name", ""), data.get("brand_name", ""),
        data.get("tagline", ""), data.get("features", "").split(","),
        data.get("commercial_type", "luxury"),
    )
    return {"script": script, "word_count": len(script.split())}


# ==================== GPU & QUEUE ====================

@app.get("/api/gpu/status")
async def get_gpu_status(admin=Depends(get_admin_user)):
    return await gpu_monitor.get_stats()


@app.get("/api/queue/status")
async def get_queue_status(admin=Depends(get_admin_user)):
    return await queue_manager.get_status()


# ==================== STORAGE ====================

@app.post("/api/storage/upload")
async def upload_file(file: UploadFile = File(...), directory: str = "", user=Depends(get_current_user)):
    contents = await file.read()
    storage_limit = subscription_manager.get_storage_limit(user.subscription_tier)
    current_usage = cloud_storage.get_storage_usage(user.id)
    if current_usage + len(contents) > storage_limit * 1024 * 1024 * 1024:
        raise HTTPException(413, "Storage limit exceeded")

    filepath = cloud_storage.save_file(user.id, file.filename, contents, directory)
    return {"filename": file.filename, "path": filepath, "size": len(contents)}


@app.get("/api/storage/files")
async def list_files(directory: str = "", user=Depends(get_current_user)):
    items = cloud_storage.list_files(user.id, directory)
    return {"files": [i.__dict__ for i in items], "storage_used": cloud_storage.get_storage_usage(user.id)}


@app.delete("/api/storage/files/{filename}")
async def delete_file(filename: str, directory: str = "", user=Depends(get_current_user)):
    deleted = cloud_storage.delete_file(user.id, filename, directory)
    return {"deleted": deleted}


# ==================== TEAM ====================

@app.post("/api/team/create")
async def create_team(name: str, user=Depends(get_current_user)):
    team_limit = subscription_manager.get_team_limit(user.subscription_tier)
    project = team_collab.create_project(name, "", user.id)
    return {"team_id": project.id, "name": name, "max_members": team_limit}


@app.get("/api/team/projects")
async def list_projects(user=Depends(get_current_user)):
    team_members = db.get_team_members(user.team_id) if user.team_id else []
    projects = team_collab.get_user_projects(user.id, [m.user_id for m in team_members])
    return {"projects": [p.__dict__ for p in projects]}


# ==================== API KEYS ====================

@app.get("/api/keys")
async def list_api_keys(user=Depends(get_current_user)):
    if not subscription_manager.can_use_feature(user.subscription_tier, "api"):
        return {"keys": [], "api_access": False}
    return {"keys": [{"key": user.api_key, "name": "Primary Key", "active": True}], "api_access": True}


@app.post("/api/keys/regenerate")
async def regenerate_api_key(user=Depends(get_current_user)):
    new_key = auth_manager.generate_api_key()
    from ai.database import db as database
    with database._get_conn() as conn:
        conn.execute("UPDATE users SET api_key = ? WHERE id = ?", (new_key, user.id))
    return {"api_key": new_key}


# ==================== ADMIN ====================

@app.get("/api/admin/stats")
async def admin_stats(admin=Depends(get_admin_user)):
    return db.get_admin_stats()


@app.get("/api/admin/users")
async def admin_users(limit: int = 50, admin=Depends(get_admin_user)):
    from ai.database import db as database
    with database._get_conn() as conn:
        rows = conn.execute("SELECT id, email, username, role, credits, subscription_tier, created_at, is_active FROM users ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return {"users": [dict(r) for r in rows]}


@app.get("/api/admin/tasks")
async def admin_tasks(limit: int = 50, admin=Depends(get_admin_user)):
    tasks = db.get_recent_tasks(limit)
    return {"tasks": tasks}


@app.get("/api/admin/revenue")
async def admin_revenue(admin=Depends(get_admin_user)):
    from ai.database import db as database
    with database._get_conn() as conn:
        monthly = conn.execute("SELECT strftime('%Y-%m', datetime(created_at, 'unixepoch')) as month, SUM(amount) as revenue FROM billing_records GROUP BY month ORDER BY month DESC LIMIT 12").fetchall()
        return {"monthly_revenue": [dict(r) for r in monthly]}


@app.post("/api/admin/credits")
async def admin_add_credits(user_id: int, amount: int, reason: str = "Admin adjustment", admin=Depends(get_admin_user)):
    db.add_credits(user_id, amount, reason)
    return {"user_id": user_id, "credits_added": amount}


# ==================== API v1 (External) ====================

@app.post("/api/v1/generate")
async def api_generate(data: Dict[str, Any], x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(401, "API key required")
    user_info = api_manager.validate_api_key(x_api_key)
    if not user_info:
        raise HTTPException(401, "Invalid API key")
    allowed, remaining, retry = api_manager.check_rate_limit(user_info["tier"], x_api_key)
    if not allowed:
        raise HTTPException(429, f"Rate limit exceeded. Retry after {retry}s")

    vconfig = ViralGenerationConfig(prompt=data.get("prompt", ""), style=data.get("style", "luxury_ad"),
                                     duration=data.get("duration", 15), fps=data.get("fps", 30))
    task_id = await viral_pipeline.generate(vconfig)
    return {"task_id": task_id, "status": "queued", "rate_limit_remaining": remaining}


@app.get("/api/v1/status/{task_id}")
async def api_status(task_id: str, x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(401, "API key required")
    result = viral_pipeline.get_task_status(task_id)
    if not result:
        result = pipeline.get_task_status(task_id)
    if not result:
        raise HTTPException(404, "Task not found")
    return {"task_id": task_id, "status": result.status.value if hasattr(result.status, 'value') else result.status,
            "progress": result.progress, "video_url": f"/api/download/{task_id}" if result.video_path else None}


@app.get("/api/v1/styles")
async def api_styles():
    from ai.viral_styles import ViralStyleManager
    return {"styles": ViralStyleManager().get_all_styles()}


@app.get("/api/v1/credits")
async def api_credits(x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(401, "API key required")
    user = db.get_user_by_api_key(x_api_key)
    if not user:
        raise HTTPException(401, "Invalid API key")
    return {"credits": user.credits, "tier": user.subscription_tier}


# ==================== LEGACY ENDPOINTS ====================

@app.get("/api/health")
async def health():
    import torch
    return {"status": "healthy", "version": "2.0.0",
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "gpu_available": torch.cuda.is_available()}


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    filepath = Path(f"./output/{filename}")
    if not filepath.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(str(filepath))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
