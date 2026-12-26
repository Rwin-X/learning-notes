from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from shop.db import Order, Product


class ShopRepo:
    def __init__(self, sessions) -> None:
        self.sessions = sessions

    async def add_product(self, **fields) -> Product:
        async with self.sessions.begin() as session:
            product = Product(**fields)
            session.add(product)
        return product

    async def products(self, only_active: bool = True) -> list[Product]:
        query = select(Product).order_by(Product.id).limit(50)
        if only_active:
            query = query.where(Product.active)
        async with self.sessions() as session:
            return list(await session.scalars(query))

    async def product(self, product_id: int) -> Product | None:
        async with self.sessions() as session:
            return await session.get(Product, product_id)

    async def toggle(self, product_id: int) -> bool:
        async with self.sessions.begin() as session:
            product = await session.get(Product, product_id)
            if product is None:
                return False
            product.active = not product.active
        return True

    async def add_order(self, user_id: int, product_id: int, amount: int,
                        charge_id: str) -> Order | None:
        """Return None if this payment was already recorded."""
        try:
            async with self.sessions.begin() as session:
                order = Order(user_id=user_id, product_id=product_id,
                              amount=amount, charge_id=charge_id)
                session.add(order)
        except IntegrityError:
            return None
        return order

    async def orders(self, limit: int = 10) -> list[Order]:
        query = select(Order).order_by(Order.id.desc()).limit(limit)
        async with self.sessions() as session:
            return list(await session.scalars(query))

    async def order(self, order_id: int) -> Order | None:
        async with self.sessions() as session:
            return await session.get(Order, order_id)

    async def mark_refunded(self, order_id: int) -> None:
        async with self.sessions.begin() as session:
            (await session.get(Order, order_id)).refunded = True
