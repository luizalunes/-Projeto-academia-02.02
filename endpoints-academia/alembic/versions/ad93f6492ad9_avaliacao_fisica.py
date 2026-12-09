"""Adiciona as chaves estrangeiras da avaliação física.

Revision ID: ad93f6492ad9
Revises:
Create Date: 2026-11-25 17:09:27.272519
"""
from typing import Sequence, Union
from alembic import op

revision: str = "ad93f6492ad9"
down_revision: Union[str, Sequence[str], None] = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("avaliacaofisica_problemafisico") as batch_op:
        batch_op.create_foreign_key(
            "fk_avaliacao_problema_avaliacao",
            "avaliacaofisica",
            ["id_avaliacaofisica"],
            ["id"],
        )
        batch_op.create_foreign_key(
            "fk_avaliacao_problema_problema",
            "problemafiscio",
            ["problemafisico"],
            ["id"],
        )


def downgrade() -> None:
    with op.batch_alter_table("avaliacaofisica_problemafisico") as batch_op:
        batch_op.drop_constraint("fk_avaliacao_problema_problema", type_="foreignkey")
        batch_op.drop_constraint("fk_avaliacao_problema_avaliacao", type_="foreignkey")
