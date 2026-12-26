import pytest_asyncio
from aiogram import Router

from harness import Client
from todo.db import connect
from todo.main import build_dispatcher
from todo.repo import TaskRepo


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def env():
    engine, sessions = await connect("sqlite+aiosqlite:///:memory:")
    repo = TaskRepo(sessions)
    yield Client(Router(), dp=build_dispatcher(repo)), repo
    await engine.dispose()


async def test_add_toggle_delete(env):
    client, repo = env
    await client.send("/new")
    await client.send("Buy milk")
    items, _, _ = await repo.page(client.user.id, 0)
    assert [t.title for t in items] == ["Buy milk"]
    await client.click(f"task:toggle:{items[0].id}:0")
    assert (await repo.page(client.user.id, 0))[0][0].done
    await client.click(f"task:delete:{items[0].id}:0")
    assert (await repo.page(client.user.id, 0))[0] == []


async def test_owner_isolation(env):
    _, repo = env
    task = await repo.add(1, "private")
    assert not await repo.delete(2, task.id)
    assert await repo.delete(1, task.id)
