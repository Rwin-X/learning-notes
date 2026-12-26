import pytest_asyncio
from aiogram import Router
from aiogram.types import PreCheckoutQuery, SuccessfulPayment

from harness import Client
from shop.config import Settings
from shop.db import connect
from shop.main import build_dispatcher
from shop.repo import ShopRepo


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def env():
    engine, sessions = await connect("sqlite+aiosqlite:///:memory:")
    shop = ShopRepo(sessions)
    settings = Settings(bot_token="123456:abc", admin_ids=[7])
    yield Client(Router(), dp=build_dispatcher(settings, shop)), shop
    await engine.dispose()


async def test_full_flow(env):
    client, shop = env
    for text in ["/add", "Guide", "A short guide", "5", "secret link"]:
        await client.send(text)
    [product] = await shop.products()
    await client.click(f"buy:{product.id}")
    assert "sendInvoice" in client.methods()

    await client.feed(pre_checkout_query=PreCheckoutQuery(
        id="1", from_user=client.user, currency="XTR", total_amount=5,
        invoice_payload=f"product:{product.id}"))
    assert client.session.requests[-1].ok

    payment = SuccessfulPayment(
        currency="XTR", total_amount=5, invoice_payload=f"product:{product.id}",
        telegram_payment_charge_id="c1", provider_payment_charge_id="")
    await client.send(successful_payment=payment)
    await client.send(successful_payment=payment)  # duplicate
    assert len(await shop.orders()) == 1

    await client.send("/refund 1")
    assert "refundStarPayment" in client.methods()
    assert (await shop.order(1)).refunded
