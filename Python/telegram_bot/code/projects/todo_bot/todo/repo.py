from sqlalchemy import func, select

from todo.db import Task

PAGE_SIZE = 5


class TaskRepo:
    def __init__(self, sessions) -> None:
        self.sessions = sessions

    async def add(self, owner_id: int, title: str) -> Task:
        async with self.sessions.begin() as session:
            task = Task(owner_id=owner_id, title=title[:100])
            session.add(task)
        return task

    async def page(self, owner_id: int, number: int) -> tuple[list[Task], int, int]:
        """Return (tasks, page number, page count)."""
        async with self.sessions() as session:
            total = await session.scalar(
                select(func.count(Task.id)).where(Task.owner_id == owner_id)
            )
            pages = max(1, -(-total // PAGE_SIZE))
            number = max(0, min(number, pages - 1))
            query = (
                select(Task).where(Task.owner_id == owner_id)
                .order_by(Task.done, Task.id)
                .offset(number * PAGE_SIZE).limit(PAGE_SIZE)
            )
            return list(await session.scalars(query)), number, pages

    async def toggle(self, owner_id: int, task_id: int) -> bool:
        async with self.sessions.begin() as session:
            task = await session.get(Task, task_id)
            if task is None or task.owner_id != owner_id:
                return False
            task.done = not task.done
        return True

    async def delete(self, owner_id: int, task_id: int) -> bool:
        async with self.sessions.begin() as session:
            task = await session.get(Task, task_id)
            if task is None or task.owner_id != owner_id:
                return False
            await session.delete(task)
        return True
