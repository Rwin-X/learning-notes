from app.services import Task


class MemoryTaskRepository:
    def __init__(self) -> None:
        self.items: list[Task] = []

    async def add(self, owner_id: int, title: str) -> Task:
        task = Task(len(self.items) + 1, owner_id, title)
        self.items.append(task)
        return task

    async def count(self, owner_id: int) -> int:
        return sum(t.owner_id == owner_id for t in self.items)
