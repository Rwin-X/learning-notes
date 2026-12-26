from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ch11.models import Note, User


async def add_note(session: AsyncSession, user_id: int, name: str, text: str) -> Note:
    if await session.get(User, user_id) is None:
        session.add(User(id=user_id, name=name[:128]))
        await session.flush()
    note = Note(user_id=user_id, text=text[:500])
    session.add(note)
    await session.commit()
    return note


async def list_notes(session: AsyncSession, user_id: int) -> list[Note]:
    query = select(Note).where(Note.user_id == user_id).order_by(Note.id).limit(20)
    return list(await session.scalars(query))


async def delete_note(session: AsyncSession, user_id: int, note_id: int) -> bool:
    # Filtering by owner stops users from deleting each other's rows.
    query = delete(Note).where(Note.id == note_id, Note.user_id == user_id)
    result = await session.execute(query)
    await session.commit()
    return result.rowcount > 0
