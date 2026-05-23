import sqlite3
import json
import time
import os
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from contextlib import contextmanager
import hashlib
import secrets


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "platform.db")


@dataclass
class User:
    id: int = 0
    email: str = ""
    username: str = ""
    password_hash: str = ""
    api_key: str = ""
    role: str = "user"
    credits: int = 0
    subscription_tier: str = "free"
    subscription_expires: float = 0
    created_at: float = 0
    is_active: bool = True
    team_id: Optional[int] = None


@dataclass
class Team:
    id: int = 0
    name: str = ""
    owner_id: int = 0
    created_at: float = 0
    max_members: int = 5
    total_credits: int = 0


@dataclass
class GenerationTask:
    id: int = 0
    user_id: int = 0
    task_type: str = ""
    prompt: str = ""
    status: str = "queued"
    progress: float = 0.0
    video_path: Optional[str] = None
    gpu_id: Optional[int] = None
    credits_used: int = 0
    created_at: float = 0
    completed_at: Optional[float] = None
    error: Optional[str] = None
    settings: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SubscriptionPlan:
    name: str = ""
    price_monthly: float = 0.0
    price_yearly: float = 0.0
    credits_per_month: int = 0
    max_resolution: str = "720p"
    max_duration: int = 15
    team_members: int = 1
    api_access: bool = False
    priority_queue: bool = False
    features: List[str] = field(default_factory=list)


SUBSCRIPTION_PLANS = {
    "free": SubscriptionPlan(
        name="Free",
        price_monthly=0,
        price_yearly=0,
        credits_per_month=10,
        max_resolution="720p",
        max_duration=15,
        team_members=1,
        api_access=False,
        priority_queue=False,
        features=["10 credits/month", "720p export", "15s max duration", "Basic styles"],
    ),
    "pro": SubscriptionPlan(
        name="Pro",
        price_monthly=29,
        price_yearly=290,
        credits_per_month=200,
        max_resolution="4K",
        max_duration=60,
        team_members=5,
        api_access=True,
        priority_queue=True,
        features=["200 credits/month", "4K export", "60s max duration", "All styles + viral",
                  "API access", "Priority queue", "5 team members", "AI voiceover", "Custom branding"],
    ),
    "enterprise": SubscriptionPlan(
        name="Enterprise",
        price_monthly=199,
        price_yearly=1990,
        credits_per_month=2000,
        max_resolution="8K",
        max_duration=300,
        team_members=50,
        api_access=True,
        priority_queue=True,
        features=["2000 credits/month", "8K export", "5min max duration", "All styles + custom",
                  "Unlimited API access", "Dedicated GPU queue", "50 team members",
                  "AI voiceover + subtitles", "Custom branding", "White-label", "Dedicated support",
                  "SLA guarantee", "On-premise option"],
    ),
}


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    api_key TEXT UNIQUE,
                    role TEXT DEFAULT 'user',
                    credits INTEGER DEFAULT 0,
                    subscription_tier TEXT DEFAULT 'free',
                    subscription_expires REAL DEFAULT 0,
                    created_at REAL DEFAULT (strftime('%s','now')),
                    is_active INTEGER DEFAULT 1,
                    team_id INTEGER
                );
                CREATE TABLE IF NOT EXISTS teams (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    owner_id INTEGER NOT NULL,
                    created_at REAL DEFAULT (strftime('%s','now')),
                    max_members INTEGER DEFAULT 5,
                    total_credits INTEGER DEFAULT 0,
                    FOREIGN KEY(owner_id) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS generation_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    task_type TEXT NOT NULL,
                    prompt TEXT,
                    status TEXT DEFAULT 'queued',
                    progress REAL DEFAULT 0.0,
                    video_path TEXT,
                    gpu_id INTEGER,
                    credits_used INTEGER DEFAULT 0,
                    created_at REAL DEFAULT (strftime('%s','now')),
                    completed_at REAL,
                    error TEXT,
                    settings TEXT DEFAULT '{}',
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS gpu_nodes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    gpu_type TEXT,
                    memory_gb INTEGER,
                    status TEXT DEFAULT 'idle',
                    current_task_id INTEGER,
                    temperature REAL,
                    utilization REAL,
                    last_heartbeat REAL
                );
                CREATE TABLE IF NOT EXISTS billing_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    plan TEXT NOT NULL,
                    period_start REAL,
                    period_end REAL,
                    status TEXT DEFAULT 'active',
                    created_at REAL DEFAULT (strftime('%s','now')),
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS api_keys (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    key_hash TEXT NOT NULL,
                    name TEXT,
                    created_at REAL DEFAULT (strftime('%s','now')),
                    last_used REAL,
                    is_active INTEGER DEFAULT 1,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS credits_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount INTEGER NOT NULL,
                    reason TEXT,
                    created_at REAL DEFAULT (strftime('%s','now')),
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );
            """)

    @contextmanager
    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def create_user(self, email: str, username: str, password: str) -> Optional[User]:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        api_key = f"ak_{secrets.token_hex(24)}"
        try:
            with self._get_conn() as conn:
                cur = conn.execute(
                    "INSERT INTO users (email, username, password_hash, api_key, credits, subscription_tier) VALUES (?, ?, ?, ?, ?, ?)",
                    (email, username, password_hash, api_key, 10, "free")
                )
                conn.execute(
                    "INSERT INTO credits_log (user_id, amount, reason) VALUES (?, ?, ?)",
                    (cur.lastrowid, 10, "Welcome credits")
                )
                return self.get_user(cur.lastrowid)
        except sqlite3.IntegrityError:
            return None

    def get_user(self, user_id: int) -> Optional[User]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            if row:
                return User(**dict(row))
        return None

    def get_user_by_email(self, email: str) -> Optional[User]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if row:
                return User(**dict(row))
        return None

    def get_user_by_api_key(self, api_key: str) -> Optional[User]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE api_key = ? AND is_active = 1", (api_key,)).fetchone()
            if row:
                return User(**dict(row))
        return None

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ? AND password_hash = ? AND is_active = 1",
                (email, password_hash)
            ).fetchone()
            if row:
                return User(**dict(row))
        return None

    def deduct_credits(self, user_id: int, amount: int, reason: str = "") -> bool:
        with self._get_conn() as conn:
            user = conn.execute("SELECT credits FROM users WHERE id = ?", (user_id,)).fetchone()
            if not user or user["credits"] < amount:
                return False
            conn.execute("UPDATE users SET credits = credits - ? WHERE id = ?", (amount, user_id))
            conn.execute("INSERT INTO credits_log (user_id, amount, reason) VALUES (?, ?, ?)",
                         (user_id, -amount, reason))
        return True

    def add_credits(self, user_id: int, amount: int, reason: str = ""):
        with self._get_conn() as conn:
            conn.execute("UPDATE users SET credits = credits + ? WHERE id = ?", (amount, user_id))
            conn.execute("INSERT INTO credits_log (user_id, amount, reason) VALUES (?, ?, ?)",
                         (user_id, amount, reason))

    def create_task(self, user_id: int, task_type: str, prompt: str, credits: int = 1,
                    settings: Optional[Dict] = None) -> int:
        with self._get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO generation_tasks (user_id, task_type, prompt, credits_used, settings) VALUES (?, ?, ?, ?, ?)",
                (user_id, task_type, prompt, credits, json.dumps(settings or {}))
            )
            return cur.lastrowid

    def update_task(self, task_id: int, **kwargs):
        fields = []
        values = []
        for k, v in kwargs.items():
            if k == "settings" and isinstance(v, dict):
                v = json.dumps(v)
            fields.append(f"{k} = ?")
            values.append(v)
        values.append(task_id)
        with self._get_conn() as conn:
            conn.execute(f"UPDATE generation_tasks SET {', '.join(fields)} WHERE id = ?", values)

    def get_task(self, task_id: int) -> Optional[GenerationTask]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM generation_tasks WHERE id = ?", (task_id,)).fetchone()
            if row:
                d = dict(row)
                d["settings"] = json.loads(d.get("settings", "{}"))
                return GenerationTask(**d)
        return None

    def get_user_tasks(self, user_id: int, limit: int = 50) -> List[GenerationTask]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM generation_tasks WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                (user_id, limit)
            ).fetchall()
            results = []
            for row in rows:
                d = dict(row)
                d["settings"] = json.loads(d.get("settings", "{}"))
                results.append(GenerationTask(**d))
            return results

    def get_queued_tasks(self, limit: int = 10) -> List[GenerationTask]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM generation_tasks WHERE status = 'queued' ORDER BY created_at ASC LIMIT ?",
                (limit,)
            ).fetchall()
            results = []
            for row in rows:
                d = dict(row)
                d["settings"] = json.loads(d.get("settings", "{}"))
                results.append(GenerationTask(**d))
            return results

    def register_gpu(self, name: str, gpu_type: str, memory_gb: int) -> int:
        with self._get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO gpu_nodes (name, gpu_type, memory_gb) VALUES (?, ?, ?)",
                (name, gpu_type, memory_gb)
            )
            return cur.lastrowid

    def update_gpu_status(self, gpu_id: int, status: str, task_id: Optional[int] = None,
                          temperature: Optional[float] = None, utilization: Optional[float] = None):
        with self._get_conn() as conn:
            fields = ["status = ?", "last_heartbeat = strftime('%s','now')"]
            values = [status]
            if task_id is not None:
                fields.append("current_task_id = ?")
                values.append(task_id)
            if temperature is not None:
                fields.append("temperature = ?")
                values.append(temperature)
            if utilization is not None:
                fields.append("utilization = ?")
                values.append(utilization)
            values.append(gpu_id)
            conn.execute(f"UPDATE gpu_nodes SET {', '.join(fields)} WHERE id = ?", values)

    def get_gpu_status(self) -> List[Dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM gpu_nodes ORDER BY id").fetchall()
            return [dict(r) for r in rows]

    def get_available_gpu(self) -> Optional[int]:
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT id FROM gpu_nodes WHERE status = 'idle' ORDER BY last_heartbeat ASC LIMIT 1"
            ).fetchone()
            return row["id"] if row else None

    def get_user_analytics(self, user_id: int) -> Dict:
        with self._get_conn() as conn:
            total = conn.execute(
                "SELECT COUNT(*) as c FROM generation_tasks WHERE user_id = ?", (user_id,)
            ).fetchone()["c"]
            completed = conn.execute(
                "SELECT COUNT(*) as c FROM generation_tasks WHERE user_id = ? AND status = 'completed'",
                (user_id,)
            ).fetchone()["c"]
            credits_used = conn.execute(
                "SELECT SUM(ABS(amount)) as s FROM credits_log WHERE user_id = ? AND amount < 0",
                (user_id,)
            ).fetchone()["s"] or 0
            return {
                "total_tasks": total,
                "completed_tasks": completed,
                "credits_used": credits_used,
                "credits_remaining": self.get_user(user_id).credits if self.get_user(user_id) else 0,
            }

    def get_admin_stats(self) -> Dict:
        with self._get_conn() as conn:
            total_users = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
            active_users = conn.execute("SELECT COUNT(*) as c FROM users WHERE is_active = 1").fetchone()["c"]
            total_tasks = conn.execute("SELECT COUNT(*) as c FROM generation_tasks").fetchone()["c"]
            queued = conn.execute("SELECT COUNT(*) as c FROM generation_tasks WHERE status = 'queued'").fetchone()["c"]
            running = conn.execute("SELECT COUNT(*) as c FROM generation_tasks WHERE status NOT IN ('queued','completed','failed')").fetchone()["c"]
            completed = conn.execute("SELECT COUNT(*) as c FROM generation_tasks WHERE status = 'completed'").fetchone()["c"]
            failed = conn.execute("SELECT COUNT(*) as c FROM generation_tasks WHERE status = 'failed'").fetchone()["c"]
            total_revenue = conn.execute("SELECT SUM(amount) as s FROM billing_records WHERE status = 'active'").fetchone()["s"] or 0
            return {
                "total_users": total_users,
                "active_users": active_users,
                "total_tasks": total_tasks,
                "queued_tasks": queued,
                "running_tasks": running,
                "completed_tasks": completed,
                "failed_tasks": failed,
                "total_revenue": float(total_revenue),
                "gpu_count": len(self.get_gpu_status()),
                "available_gpus": sum(1 for g in self.get_gpu_status() if g["status"] == "idle"),
            }

    def create_billing_record(self, user_id: int, amount: float, plan: str, period_days: int = 30):
        now = time.time()
        with self._get_conn() as conn:
            conn.execute(
                "INSERT INTO billing_records (user_id, amount, plan, period_start, period_end) VALUES (?, ?, ?, ?, ?)",
                (user_id, amount, plan, now, now + period_days * 86400)
            )

    def get_recent_tasks(self, limit: int = 20) -> List[Dict]:
        with self._get_conn() as conn:
            rows = conn.execute(
                """SELECT t.*, u.username, u.email FROM generation_tasks t
                   JOIN users u ON t.user_id = u.id
                   ORDER BY t.created_at DESC LIMIT ?""", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_team_members(self, team_id: int) -> List[User]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM users WHERE team_id = ?", (team_id,)).fetchall()
            return [User(**dict(r)) for r in rows]


db = Database()
