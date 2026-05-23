import asyncio
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum
import logging


logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    FREE = 0
    PRO = 1
    ENTERPRISE = 2


@dataclass
class QueueItem:
    task_id: int
    user_id: int
    priority: TaskPriority
    task_type: str
    config: Dict[str, Any]
    queued_at: float
    gpu_id: Optional[int] = None


class GPUQueueManager:
    def __init__(self, max_concurrent: int = 4):
        self.max_concurrent = max_concurrent
        self.queue: List[QueueItem] = []
        self.running: Dict[int, QueueItem] = {}
        self.gpu_assignments: Dict[int, int] = {}
        self._lock = asyncio.Lock()

    async def enqueue(self, task_id: int, user_id: int, tier: str,
                      task_type: str, config: Dict[str, Any]) -> int:
        priority_map = {"free": TaskPriority.FREE, "pro": TaskPriority.PRO, "enterprise": TaskPriority.ENTERPRISE}
        priority = priority_map.get(tier, TaskPriority.FREE)

        item = QueueItem(
            task_id=task_id,
            user_id=user_id,
            priority=priority,
            task_type=task_type,
            config=config,
            queued_at=time.time(),
        )

        async with self._lock:
            self.queue.append(item)
            self.queue.sort(key=lambda x: (x.priority.value, x.queued_at))
            position = self.queue.index(item) + 1

        return position

    async def dequeue(self) -> Optional[QueueItem]:
        async with self._lock:
            if len(self.running) >= self.max_concurrent:
                return None
            if not self.queue:
                return None
            item = self.queue.pop(0)
            self.running[item.task_id] = item
            return item

    async def complete_task(self, task_id: int):
        async with self._lock:
            self.running.pop(task_id, None)
            for gpu_id, tid in list(self.gpu_assignments.items()):
                if tid == task_id:
                    del self.gpu_assignments[gpu_id]

    async def assign_gpu(self, task_id: int, gpu_id: int):
        async with self._lock:
            self.gpu_assignments[gpu_id] = task_id

    async def get_queue_position(self, task_id: int) -> int:
        async with self._lock:
            for i, item in enumerate(self.queue):
                if item.task_id == task_id:
                    return i + 1
        return 0

    async def get_status(self) -> Dict[str, Any]:
        async with self._lock:
            return {
                "queue_length": len(self.queue),
                "running_count": len(self.running),
                "max_concurrent": self.max_concurrent,
                "queue": [
                    {
                        "task_id": item.task_id,
                        "priority": item.priority.name,
                        "task_type": item.task_type,
                        "waiting_time": round(time.time() - item.queued_at, 1),
                    }
                    for item in self.queue[:10]
                ],
                "running": [
                    {
                        "task_id": item.task_id,
                        "gpu_id": item.gpu_id,
                        "task_type": item.task_type,
                    }
                    for item in self.running.values()
                ],
            }

    async def cancel_task(self, task_id: int) -> bool:
        async with self._lock:
            for i, item in enumerate(self.queue):
                if item.task_id == task_id:
                    self.queue.pop(i)
                    return True
            if task_id in self.running:
                self.running.pop(task_id)
                return True
        return False


class GPUNodeMonitor:
    def __init__(self, db_path: str = ""):
        self.nodes: Dict[int, Dict] = {}
        self._lock = asyncio.Lock()

    async def register_node(self, node_id: int, name: str, gpu_type: str, memory_gb: int):
        async with self._lock:
            self.nodes[node_id] = {
                "id": node_id,
                "name": name,
                "gpu_type": gpu_type,
                "memory_gb": memory_gb,
                "status": "idle",
                "current_task": None,
                "temperature": 45.0,
                "utilization": 0.0,
                "memory_used": 0,
                "last_heartbeat": time.time(),
                "uptime": 0,
                "total_tasks_completed": 0,
            }

    async def update_heartbeat(self, node_id: int, **kwargs):
        async with self._lock:
            if node_id in self.nodes:
                self.nodes[node_id].update(kwargs)
                self.nodes[node_id]["last_heartbeat"] = time.time()

    async def get_available_node(self) -> Optional[int]:
        async with self._lock:
            for nid, node in sorted(self.nodes.items()):
                if node["status"] == "idle":
                    return nid
        return None

    async def get_all_nodes(self) -> List[Dict]:
        async with self._lock:
            return list(self.nodes.values())

    async def get_stats(self) -> Dict:
        async with self._lock:
            total = len(self.nodes)
            idle = sum(1 for n in self.nodes.values() if n["status"] == "idle")
            busy = sum(1 for n in self.nodes.values() if n["status"] == "busy")
            avg_temp = sum(n["temperature"] for n in self.nodes.values()) / max(total, 1)
            avg_util = sum(n["utilization"] for n in self.nodes.values()) / max(total, 1)
            total_completed = sum(n["total_tasks_completed"] for n in self.nodes.values())
            return {
                "total_nodes": total,
                "idle_nodes": idle,
                "busy_nodes": busy,
                "avg_temperature": round(avg_temp, 1),
                "avg_utilization": round(avg_util, 1),
                "total_tasks_completed": total_completed,
                "nodes": list(self.nodes.values()),
            }


queue_manager = GPUQueueManager()
gpu_monitor = GPUNodeMonitor()
