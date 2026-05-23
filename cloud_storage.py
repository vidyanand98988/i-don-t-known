import os
import shutil
import time
from pathlib import Path
from typing import Optional, List, Dict
from dataclasses import dataclass


@dataclass
class StorageItem:
    name: str
    path: str
    size_bytes: int
    created_at: float
    is_directory: bool
    url: Optional[str] = None


class CloudStorage:
    def __init__(self, base_path: str = "./storage"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_user_path(self, user_id: int) -> Path:
        path = self.base_path / str(user_id)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def save_file(self, user_id: int, filename: str, data: bytes,
                  directory: str = "") -> str:
        user_path = self._get_user_path(user_id)
        if directory:
            user_path = user_path / directory
            user_path.mkdir(parents=True, exist_ok=True)

        filepath = user_path / filename
        with open(filepath, "wb") as f:
            f.write(data)

        return str(filepath)

    def read_file(self, user_id: int, filename: str, directory: str = "") -> Optional[bytes]:
        user_path = self._get_user_path(user_id)
        filepath = (user_path / directory / filename) if directory else (user_path / filename)

        if not filepath.exists():
            return None

        with open(filepath, "rb") as f:
            return f.read()

    def delete_file(self, user_id: int, filename: str, directory: str = "") -> bool:
        user_path = self._get_user_path(user_id)
        filepath = (user_path / directory / filename) if directory else (user_path / filename)

        if filepath.exists() and filepath.is_file():
            filepath.unlink()
            return True
        return False

    def list_files(self, user_id: int, directory: str = "") -> List[StorageItem]:
        user_path = self._get_user_path(user_id)
        target_path = (user_path / directory) if directory else user_path

        if not target_path.exists():
            return []

        items = []
        for item in target_path.iterdir():
            stat = item.stat()
            items.append(StorageItem(
                name=item.name,
                path=str(item),
                size_bytes=stat.st_size,
                created_at=stat.st_ctime,
                is_directory=item.is_dir(),
            ))

        items.sort(key=lambda x: x.created_at, reverse=True)
        return items

    def get_storage_usage(self, user_id: int) -> int:
        user_path = self._get_user_path(user_id)
        total = 0
        for item in user_path.rglob("*"):
            if item.is_file():
                total += item.stat().st_size
        return total

    def create_directory(self, user_id: int, directory: str) -> bool:
        user_path = self._get_user_path(user_id)
        target_path = user_path / directory
        try:
            target_path.mkdir(parents=True, exist_ok=True)
            return True
        except OSError:
            return False

    def move_file(self, user_id: int, source: str, destination: str) -> bool:
        user_path = self._get_user_path(user_id)
        src_path = user_path / source
        dst_path = user_path / destination

        if not src_path.exists():
            return False

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src_path), str(dst_path))
        return True

    def get_download_url(self, user_id: int, filename: str, base_url: str = "") -> str:
        if base_url:
            return f"{base_url}/api/storage/{user_id}/{filename}"
        return f"/api/storage/{user_id}/{filename}"


cloud_storage = CloudStorage()
