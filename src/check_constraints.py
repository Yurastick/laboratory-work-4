
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from db import engine


def show_values():
    with engine.connect() as conn:
        user = conn.execute(
            text("SELECT id, balance FROM users ORDER BY id LIMIT 1")
        ).first()

        product = conn.execute(
            text("SELECT id, stock FROM products ORDER BY id LIMIT 1")
        ).first()

        print(f"Баланс до/после: {user.balance}")
        print(f"Склад до/после: {product.stock}")


def test_balance():
    print("\n--- Проверка отрицательного баланса ---")

    with engine.connect() as conn:
        before = conn.execute(
            text("SELECT id, balance FROM users ORDER BY id LIMIT 1")
        ).first()

    print("До:", before.balance)

    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    UPDATE users
                    SET balance = -1
                    WHERE id = :id
                """),
                {"id": before.id}
            )
    except IntegrityError as error:
        print("БАЗА ОТКЛОНИЛА ОПЕРАЦИЮ:")
        print(str(error.orig))

    with engine.connect() as conn:
        after = conn.execute(
            text("SELECT balance FROM users WHERE id = :id"),
            {"id": before.id}
        ).scalar_one()

    print("После:", after)


def test_stock():
    print("\n--- Проверка отрицательного склада ---")

    with engine.connect() as conn:
        before = conn.execute(
            text("SELECT id, stock FROM products ORDER BY id LIMIT 1")
        ).first()

    print("До:", before.stock)

    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    UPDATE products
                    SET stock = -1
                    WHERE id = :id
                """),
                {"id": before.id}
            )
    except IntegrityError as error:
        print("БАЗА ОТКЛОНИЛА ОПЕРАЦИЮ:")
        print(str(error.orig))

    with engine.connect() as conn:
        after = conn.execute(
            text("SELECT stock FROM products WHERE id = :id"),
            {"id": before.id}
        ).scalar_one()

    print("После:", after)


if __name__ == "__main__":
    test_balance()
    test_stock()
