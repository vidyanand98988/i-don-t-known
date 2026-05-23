import time
import secrets
import hashlib
from typing import Optional, Tuple
from dataclasses import dataclass
import jwt


JWT_SECRET = secrets.token_hex(32)
JWT_ALGORITHM = "HS256"
JWT_EXPIRY = 86400 * 7


@dataclass
class AuthToken:
    access_token: str
    token_type: str = "bearer"
    expires_in: int = JWT_EXPIRY


class AuthManager:
    def __init__(self):
        self.secret = JWT_SECRET

    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password: str, hash: str) -> bool:
        return self.hash_password(password) == hash

    def create_token(self, user_id: int, email: str, role: str, tier: str) -> str:
        payload = {
            "user_id": user_id,
            "email": email,
            "role": role,
            "tier": tier,
            "iat": int(time.time()),
            "exp": int(time.time()) + JWT_EXPIRY,
        }
        return jwt.encode(payload, self.secret, algorithm=JWT_ALGORITHM)

    def verify_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, self.secret, algorithms=[JWT_ALGORITHM])
            if payload["exp"] < time.time():
                return None
            return payload
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None

    def refresh_token(self, token: str) -> Optional[str]:
        payload = self.verify_token(token)
        if not payload:
            return None
        return self.create_token(
            payload["user_id"],
            payload["email"],
            payload["role"],
            payload["tier"],
        )

    def generate_api_key(self) -> str:
        return f"ak_{secrets.token_hex(32)}"

    def hash_api_key(self, api_key: str) -> str:
        return hashlib.sha256(api_key.encode()).hexdigest()


auth_manager = AuthManager()
