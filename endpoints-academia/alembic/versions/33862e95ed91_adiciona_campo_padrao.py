
"""adiciona campo padrao

Revision ID: 33862e95ed91
Revises: cc83ad3fdf8a
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '33862e95ed91'
down_revision: Union[str, Sequence[str], None] = 'cc83ad3fdf8a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def coluna_existe(tabela, coluna):
    inspector = sa.inspect(op.get_bind())

    if not inspector.has_table(tabela):
        return False

    colunas = [
        item["name"]
        for item in inspector.get_columns(tabela)
    ]

    return coluna in colunas


def upgrade() -> None:

    # Remove a tabela antiga, caso ainda exista.
    inspector = sa.inspect(op.get_bind())

    if inspector.has_table("alteracao_treino"):
        op.drop_table("alteracao_treino")

    # O CPF do instrutor já foi adicionado
    # na execução parcial anterior.
    if not coluna_existe("instrutor", "cpf"):
        op.add_column(
            "instrutor",
            sa.Column("cpf", sa.String(), nullable=True)
        )

    # Reconstrói a tabela series.
    # Os registros antigos serão descartados.
    op.execute("DELETE FROM series")
    op.drop_table("series")

    op.create_table(
        "series",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
            autoincrement=True,
            nullable=False
        ),
        sa.Column("numero", sa.Integer(), nullable=True),
        sa.Column("peso", sa.Float(), nullable=True),
        sa.Column(
            "id_treino_exercicio",
            sa.Integer(),
            nullable=True
        ),
        sa.ForeignKeyConstraint(
            ["id_treino_exercicio"],
            ["treino_exercicio.id"],
            name="fk_series_treino_exercicio"
        )
    )

    # Adiciona padrao aos treinos existentes.
    if not coluna_existe("treino", "padrao"):
        op.add_column(
            "treino",
            sa.Column("padrao", sa.Boolean(), nullable=True)
        )

    # Os treinos já existentes serão considerados
    # treinos personalizados, não modelos padrão.
    op.execute(
        "UPDATE treino SET padrao = 0 WHERE padrao IS NULL"
    )

    # Adiciona CPF aos usuários permitindo NULL,
    # pois já existem usuários cadastrados sem CPF.
    if not coluna_existe("usuario", "cpf"):
        op.add_column(
            "usuario",
            sa.Column("cpf", sa.String(), nullable=True)
        )


def downgrade() -> None:

    # Reconstrói a tabela series no formato antigo.
    op.drop_table("series")

    op.create_table(
        "series",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
            autoincrement=True,
            nullable=False
        ),
        sa.Column("numero", sa.Integer(), nullable=True),
        sa.Column("peso", sa.Float(), nullable=True),
        sa.Column("id_exercicio", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["id_exercicio"],
            ["exercicio.id"]
        )
    )

    # Remove CPF dos usuários.
    if coluna_existe("usuario", "cpf"):
        op.drop_column("usuario", "cpf")

    # Remove padrao dos treinos.
    if coluna_existe("treino", "padrao"):
        op.drop_column("treino", "padrao")

    # Remove CPF dos instrutores.
    if coluna_existe("instrutor", "cpf"):
        op.drop_column("instrutor", "cpf")

    # Restaura a tabela antiga vazia.
    inspector = sa.inspect(op.get_bind())

    if not inspector.has_table("alteracao_treino"):
        op.create_table(
            "alteracao_treino",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("id_treino", sa.Integer(), nullable=True),
            sa.Column("id_instrutor", sa.Integer(), nullable=True),
            sa.Column("data_alteracao", sa.Date(), nullable=True),
            sa.ForeignKeyConstraint(
                ["id_instrutor"], ["instrutor.id"]
            ),
            sa.ForeignKeyConstraint(
                ["id_treino"], ["treino.id"]
            )
        )
