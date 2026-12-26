"""Business rules: no aiogram and no SQL here."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Task:
    id: int
    owner_id: int
    title: str


class TaskRepository(Protocol):
    async def add(self, owner_id: int, title: str) -> Task: ...
    async def count(self, owner_id: int) -> int: ...


class LimitReached(Exception):
    pass


class TaskService:
    def __init__(self, repo: TaskRepository, limit: int = 100) -> None:
        self.repo, self.limit = repo, limit

    async def create(self, owner_id: int, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("empty title")
        if await self.repo.count(owner_id) >= self.limit:
            raise LimitReached
        return await self.repo.add(owner_id, title[:200])
