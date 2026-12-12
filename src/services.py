
"""Сервис создания заказа с блокировкой строк PostgreSQL."""

from sqlalchemy import select

from models import Order, Product, User


class OutOfStockError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


def create_order(session, user_id, product_id):
    with session.begin():
        # Блокируем строку пользователя до конца транзакции
        user = session.execute(
            select(User)
            .where(User.id == user_id)
            .with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise LookupError("Пользователь не найден")

        # Блокируем строку товара
        product = session.execute(
            select(Product)
            .where(Product.id == product_id)
            .with_for_update()
        ).scalar_one_or_none()

        if product is None:
            raise LookupError("Товар не найден")

        price = product.price

        if product.stock <= 0:
            raise OutOfStockError("Товара нет в наличии")

        if user.balance < price:
            raise InsufficientFundsError("Недостаточно средств")

        user.balance -= price
        product.stock -= 1

        session.add(
            Order(
                user_id=user_id,
                product_id=product_id,
                amount=price
            )
        )
