from sqlalchemy import create_engine, Column, String, Integer, ForeignKey, Date, Float, Boolean
from sqlalchemy.orm import declarative_base, relationship
from datetime import date

db = create_engine("sqlite:///banco.db")

Base = declarative_base()


class Usuario(Base):
    __tablename__ = "usuario"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=True)
    email = Column("email", String, nullable=True, unique=True)
    senha= Column("senha", String, nullable=True)
    telefone= Column("telefone", String, nullable=True)
    cpf = Column("cpf", String, nullable=True)
    sexo= Column("sexo", String, nullable=True)
    foto= Column("foto", String, nullable=True)


    matricula = relationship(
        "Matricula",
        back_populates= "usuario",
        cascade= "all"
    )

    treino_usuario = relationship(
        "Treino_Usuario",
        back_populates= "usuario",
        cascade= "all"
    )

    avaliacaofisica = relationship(
        "AvaliacaoFisica",
        back_populates= "usuario",
        cascade= "all"
    )


    def __init__(self, nome, email, senha, sexo, cpf =None, telefone = None, foto = None):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.telefone = telefone
        self.cpf =cpf
        self.sexo = sexo
        self.foto = foto


class Instrutor(Base):
    __tablename__ = "instrutor"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=True)
    email = Column("email", String, nullable=True, unique=True)
    senha= Column("senha", String, nullable=True)
    telefone= Column("telefone", String, nullable=True)
    cpf= Column("cpf", String, nullable=True)
    administrador = Column("administrador", Boolean, nullable= True)

    alteracoes_treino = relationship("Alteracao_Treino", back_populates="instrutor")

    def __init__(self, nome, email, senha, cpf =None, telefone = None, administrador = False):
            self.nome = nome
            self.email = email
            self.senha = senha
            self.telefone = telefone
            self.cpf =cpf
            self.administrador = administrador

class Treino(Base):
    __tablename__ = "treino"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=True)
    padrao = Column("padrao", Boolean, nullable=True)
    objetivo = Column("objetivo", String, nullable=True)
    descricao = Column("descricao", String, nullable=True)

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "treino",
        cascade= "all,  delete-orphan"
    )

    treino_usuario = relationship(
        "Treino_Usuario",
        back_populates= "treino",
        cascade= "all"
    )

    alteracoes = relationship("Alteracao_Treino", back_populates="treino", cascade="all, delete-orphan")
    historicos = relationship("HistoricoTreino", back_populates="treino", cascade="all, delete-orphan")

    def __init__(self, nome, objetivo, padrao = False, descricao = None):
         self.nome = nome
         self.padrao = padrao
         self.objetivo = objetivo
         self.descricao = descricao


class Exercicio(Base):
    __tablename__ = "exercicio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=True)
    grupo = Column("grupo", String, nullable=True)
    imagem = Column("imagem", String, nullable=True)
    video = Column("video", String, nullable=True)

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "exercicio",
        cascade= "all"
    )
    equipamentos = relationship("Exercicio_Equipamento", back_populates="exercicio", cascade="all, delete-orphan")

    def __init__(self, nome, grupo, imagem, video = None):
        self.nome = nome
        self.grupo = grupo
        self.imagem =  imagem
        self.video = video

class Series(Base):
    __tablename__ = "series"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    numero = Column("numero", Integer, nullable=True)
    peso = Column("peso", Float, default= 0)
    id_treino_exercicio = Column("id_treino_exercicio", Integer, ForeignKey("treino_exercicio.id"), nullable=True)

    treino_exercicio = relationship(
        "Treino_Exercicio",
        back_populates= "series"
    )

    def __init__(self, numero, id_treino_exercicio, peso = None):
        self.numero = numero
        self.id_treino_exercicio= id_treino_exercicio
        self.peso = peso

class Plano(Base):
    __tablename__ = "plano"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=True)
    valor = Column("valor", Float, nullable=True)
    descricao = Column("descricao", String, nullable=True)
    duracao = Column("duracao", String, nullable=True)

    matricula = relationship(
        "Matricula",
        back_populates= "plano"
    )

    def __init__(self, nome, valor, descricao, duracao):
        self.nome = nome
        self.valor = valor
        self.descricao = descricao
        self.duracao = duracao


class Matricula(Base):
    __tablename__ = "matricula"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable=True)
    id_plano = Column("id_plano", Integer, ForeignKey("plano.id"), nullable=True)
    status = Column("status", String, nullable=True)
    data_inicio = Column("data_inicio", Date, nullable=True)
    data_vencimento = Column("data_vencimento", Date, nullable=True)
    data_pagamento = Column("data_pagamento", Date, default= None)

    usuario = relationship(
        "Usuario",
        back_populates= "matricula"
    )

    plano = relationship(
        "Plano",
        back_populates="matricula"
    )

    def __init__(self, id_usuario, id_plano, data_inicio, data_vencimento, status = "ativo", ):
        self.id_usuario = id_usuario
        self.id_plano = id_plano
        self.data_inicio = data_inicio
        self.data_vencimento = data_vencimento
        self.status = status


class Equipamento(Base):
    __tablename__ = "equipamento"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False)
    descricao = Column(String, nullable=True)

    exercicios = relationship("Exercicio_Equipamento", back_populates="equipamento", cascade="all, delete-orphan")

    def __init__(self, nome, descricao=None):
        self.nome = nome
        self.descricao = descricao


class Exercicio_Equipamento(Base):
    __tablename__ = "exercicio_equipamento"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_exercicio = Column(Integer, ForeignKey("exercicio.id"), nullable=False)
    id_equipamento = Column(Integer, ForeignKey("equipamento.id"), nullable=False)

    exercicio = relationship("Exercicio", back_populates="equipamentos")
    equipamento = relationship("Equipamento", back_populates="exercicios")


class HistoricoTreino(Base):
    __tablename__ = "historico_treino"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id"), nullable=False)
    id_treino = Column(Integer, ForeignKey("treino.id"), nullable=False)
    data_realizacao = Column(Date, nullable=False, default=date.today)
    observacoes = Column(String, nullable=True)

    usuario = relationship("Usuario")
    treino = relationship("Treino", back_populates="historicos")


class Alteracao_Treino(Base):
    __tablename__ = "alteracao_treino"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_treino = Column(Integer, ForeignKey("treino.id"), nullable=False)
    id_instrutor = Column(Integer, ForeignKey("instrutor.id"), nullable=False)
    data_alteracao = Column(Date, nullable=False, default=date.today)

    treino = relationship("Treino", back_populates="alteracoes")
    instrutor = relationship("Instrutor", back_populates="alteracoes_treino")

    def __init__(self, id_treino, id_instrutor):
        self.id_treino = id_treino
        self.id_instrutor = id_instrutor
        self.data_alteracao = date.today()


class AvaliacaoFisica(Base):
    __tablename__ = "avaliacaofisica"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    resumo = Column("resumo", String)
    peso = Column("peso", Float, nullable=True)
    gorduracorporal = Column("gorduracorporal", Float, nullable=True)
    imc = Column("imc", Float, nullable= True)
    fcrepouso = Column("fceposuo", Integer, nullable=True)
    bracoesquerdo = Column("bracoesquerdo", Float, default= 0)
    bracodireito = Column("bracodireito", Float, default=0)
    cintura = Column("cintura", Float, default=0)
    abdomen = Column("abdomen", Float, default=0)
    quadril = Column("quadril", Float, default=0)
    coxaesquerda = Column("coxaesquerda", Float, default=0)
    coxadireita = Column("coxadireita", Float, default=0)
    panturrilhaesquerda = Column("panturrilhaesquerda", Float, default=0)
    panturrilhadireita = Column("panturrilhadireita", Float, default=0)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable= True)

    usuario = relationship(
        "Usuario",
        back_populates="avaliacaofisica"
    )

    avaliacaofisica_problemafisico = relationship(
        "AvaliacaoFisica_ProblemaFisico",
        back_populates= "avaliacaofisica",
        cascade= "all"
    )

    def __init__(self, resumo, peso, gorduracorporal, imc, fcrepouso, bracoesquerdo, bracodireito, cintura, abdomen, quadril, coxaesquerda, coxadireita, panturrilhaesquerda, panturrilhadireita, id_usuario):
        self.resumo = resumo
        self.peso = peso
        self.gorduracorporal = gorduracorporal
        self.imc = imc
        self.fcrepouso = fcrepouso
        self.bracoesquerdo = bracoesquerdo
        self.bracodireito = bracodireito
        self.cintura = cintura
        self.abdomen = abdomen
        self.quadril = quadril
        self.coxaesquerda = coxaesquerda
        self.coxadireita = coxadireita
        self.panturrilhaesquerda = panturrilhaesquerda
        self.panturrilhadireita = panturrilhadireita
        self.id_usuario = id_usuario

class ProblemaFisico(Base):
    __tablename__ = "problemafiscio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    descricao = Column("descricao", String, nullable=True)

    avaliacaofisica_problemafisico = relationship(
        "AvaliacaoFisica_ProblemaFisico",
        back_populates= "problemafisico",
    )

    def __init__(self, descricao):
        self.descricao = descricao


class Treino_Exercicio(Base):
    __tablename__ = "treino_exercicio"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_treino = Column("id_treino", Integer, ForeignKey("treino.id"), nullable=True)
    id_exercicio = Column("id_exercicio", Integer, ForeignKey("exercicio.id"), nullable=True)

    treino = relationship(
        "Treino",
        back_populates= "treino_exercicio"
    )

    exercicio = relationship(
        "Exercicio",
        back_populates= "treino_exercicio"
    )

    series = relationship(
        "Series",
        back_populates= "treino_exercicio",
        cascade= "all, delete-orphan"
    )

    def __init__(self, id_treino, id_exercicio):
        self.id_treino = id_treino
        self.id_exercicio = id_exercicio

class Treino_Usuario(Base):
    __tablename__ = "treino_usuario"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_treino = Column("id_treino", Integer, ForeignKey("treino.id"), nullable=True)
    id_usuario = Column("id_usuario", Integer, ForeignKey("usuario.id"), nullable=True)

    treino = relationship(
        "Treino",
        back_populates= "treino_usuario"
    )

    usuario = relationship(
        "Usuario",
        back_populates= "treino_usuario"
    )

    def __init__(self, id_treino, id_usuario):
        self.id_treino = id_treino
        self.id_usuario = id_usuario 

class AvaliacaoFisica_ProblemaFisico(Base):
    __tablename__ = "avaliacaofisica_problemafisico"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    id_avaliacaofisica = Column("id_avaliacaofisica", Integer, ForeignKey("avaliacaofisica.id"), nullable=True)
    id_problemafisico = Column("problemafisico", Integer, ForeignKey("problemafiscio.id"), nullable=True)

    avaliacaofisica = relationship(
        "AvaliacaoFisica",
        back_populates="avaliacaofisica_problemafisico"
    )

    problemafisico = relationship(
        "ProblemaFisico",
        back_populates="avaliacaofisica_problemafisico"
    )    

Base.metadata.create_all(bind=db)