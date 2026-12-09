"""Adiciona o campo administrador ao instrutor e ajusta telefones.

Revision ID: cc83ad3fdf8a
Revises: ad93f6492ad9
Create Date: 2026-12-03 09:36:20.711244
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "cc83ad3fdf8a"
down_revision: Union[str, Sequence[str], None] = "ad93f6492ad9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("instrutor") as batch_op:
        batch_op.add_column(sa.Column("administrador", sa.Boolean(), nullable=True))
        batch_op.alter_column(
            "telefone", existing_type=sa.INTEGER(), type_=sa.String(), existing_nullable=True
        )
    with op.batch_alter_table("usuario") as batch_op:
        batch_op.alter_column(
            "telefone", existing_type=sa.INTEGER(), type_=sa.String(), existing_nullable=True
        )


def downgrade() -> None:
    with op.batch_alter_table("usuario") as batch_op:
        batch_op.alter_column(
            "telefone", existing_type=sa.String(), type_=sa.INTEGER(), existing_nullable=True
        )
    with op.batch_alter_table("instrutor") as batch_op:
        batch_op.alter_column(
            "telefone", existing_type=sa.String(), type_=sa.INTEGER(), existing_nullable=True
        )
        batch_op.drop_column("administrador")
