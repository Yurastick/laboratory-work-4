"""add nonnegative constraints

Revision ID: b96af0cce481
Revises: 
Create Date: 2026-12-13 00:48:02.521181

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'b96af0cce481'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_users_balance_nonnegative",
        "users",
        "balance >= 0"
    )

    op.create_check_constraint(
        "ck_products_stock_nonnegative",
        "products",
        "stock >= 0"
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_products_stock_nonnegative",
        "products",
        type_="check"
    )

    op.drop_constraint(
        "ck_users_balance_nonnegative",
        "users",
        type_="check"
    )