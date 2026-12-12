
"""Сервис создания заказа через условные атомарные UPDATE."""

from sqlalchemy import select, update

from models import Order, Product, User


class OutOfStockError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


def create_order(session, user_id, product_id):
    with session.begin():

        # Получаем цену товара
        price = session.execute(
            select(Product.price).where(Product.id == product_id)
        ).scalar_one_or_none()

        if price is None:
            raise LookupError("Товар не найден")

        # Проверяем существование пользователя
        user_exists = session.execute(
            select(User.id).where(User.id == user_id)
        ).scalar_one_or_none()

        if user_exists is None:
            raise LookupError("Пользователь не найден")

        # Атомарно списываем деньги, только если их достаточно
        result = session.execute(
            update(User)
            .where(
                User.id == user_id,
                User.balance >= price
            )
            .values(balance=User.balance - price)
        )

        if result.rowcount == 0:
            raise InsufficientFundsError("Недостаточно средств")

        # Атомарно уменьшаем склад, только если товар есть
        result = session.execute(
            update(Product)
            .where(
                Product.id == product_id,
                Product.stock > 0
            )
            .values(stock=Product.stock - 1)
        )

        if result.rowcount == 0:
            raise OutOfStockError("Товара нет в наличии")

        # Создаём заказ
        session.add(
            Order(
                user_id=user_id,
                product_id=product_id,
                amount=price
            )
        )
