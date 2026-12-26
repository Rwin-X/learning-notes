from guard.db import ChatSettings, Warning_


class GuardRepo:
    def __init__(self, sessions) -> None:
        self.sessions = sessions

    async def warn(self, chat_id: int, user_id: int) -> int:
        async with self.sessions.begin() as session:
            row = await session.get(Warning_, (chat_id, user_id))
            if row is None:
                row = Warning_(chat_id=chat_id, user_id=user_id, count=0)
                session.add(row)
            row.count += 1
        return row.count

    async def reset(self, chat_id: int, user_id: int) -> None:
        async with self.sessions.begin() as session:
            row = await session.get(Warning_, (chat_id, user_id))
            if row:
                await session.delete(row)

    async def antilink(self, chat_id: int) -> bool:
        async with self.sessions() as session:
            row = await session.get(ChatSettings, chat_id)
            return row.antilink if row else True

    async def set_antilink(self, chat_id: int, enabled: bool) -> None:
        async with self.sessions.begin() as session:
            await session.merge(ChatSettings(chat_id=chat_id, antilink=enabled))
