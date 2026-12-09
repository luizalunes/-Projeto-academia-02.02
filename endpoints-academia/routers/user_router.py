from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from dependecis import (
    sessao, VerificarTokenUsuario, VerificarTokenUsuarioOuInstrutor,
    VerificarTokenInstrutor, CriarAccessToken, CriarRefreshToken,
)
from models import Usuario, Instrutor
from schemas import UsuarioEntrada, AlterarPerfil
from config import bcrypt_context

user_router = APIRouter(tags=["user"])


@user_router.get("/usuarios")
async def ListarUsuarios(instrutor: Instrutor = Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    return session.query(Usuario).all()


@user_router.get("/usuario/")
async def BuscarUsuario(
    nome: str | None = None, email: str | None = None,
    telefone: str | None = None, sexo: str | None = None,
    cpf: str | None = None,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    filtros = []
    if nome:
        filtros.append(Usuario.nome.ilike(f"%{nome}%"))
    if email:
        filtros.append(Usuario.email == email)
    if telefone:
        filtros.append(Usuario.telefone == telefone)
    if sexo:
        filtros.append(Usuario.sexo == sexo)
    if cpf:
        filtros.append(Usuario.cpf == cpf)
    if not filtros:
        raise HTTPException(status_code=400, detail="Informe pelo menos um atributo para realizar a busca!")
    resultado = session.query(Usuario).filter(*filtros).all()
    if not resultado:
        raise HTTPException(status_code=404, detail="Nenhum usuário encontrado!")
    return resultado


@user_router.post("/usuario", status_code=201)
async def Cadastro(dados: UsuarioEntrada, session=Depends(sessao)):
    if session.query(Usuario).filter(Usuario.email == dados.email).first():
        raise HTTPException(status_code=409, detail="Email já existe!")
    informacoes = dados.model_dump()
    informacoes["senha"] = bcrypt_context.hash(informacoes["senha"])
    novo_usuario = Usuario(**informacoes)
    session.add(novo_usuario)
    session.commit()
    session.refresh(novo_usuario)
    return novo_usuario


@user_router.post("/usuario/login")
async def Login(formlogin: OAuth2PasswordRequestForm = Depends(), session=Depends(sessao)):
    usuario = session.query(Usuario).filter(Usuario.email == formlogin.username).first()
    if not usuario or not bcrypt_context.verify(formlogin.password, usuario.senha):
        raise HTTPException(status_code=401, detail="Email ou senha incorretos!")
    return {
        "access_token": CriarAccessToken(usuario.id, "usuario"),
        "refresh_token": CriarRefreshToken(usuario.id, "usuario"),
        "token_type": "Bearer",
    }


@user_router.get("/usuario/perfil")
async def MeuPerfil(user: Usuario = Depends(VerificarTokenUsuario)):
    return user


@user_router.get("/painel/aluno")
async def PainelAluno(user: Usuario = Depends(VerificarTokenUsuario), session=Depends(sessao)):
    from models import Treino_Usuario, Matricula, AvaliacaoFisica
    return {
        "aluno": user,
        "total_treinos": session.query(Treino_Usuario).filter(Treino_Usuario.id_usuario == user.id).count(),
        "matricula_ativa": session.query(Matricula).filter(Matricula.id_usuario == user.id, Matricula.status == "ativo").first(),
        "ultima_avaliacao": session.query(AvaliacaoFisica).filter(AvaliacaoFisica.id_usuario == user.id).order_by(AvaliacaoFisica.id.desc()).first(),
    }


@user_router.patch("/usuario/perfil")
async def EditarPerfil(
    dados: AlterarPerfil, senhaatual: str | None = None,
    user: Usuario = Depends(VerificarTokenUsuario), session=Depends(sessao),
):
    alteracoes = dados.model_dump(exclude_unset=True)
    if "senha" in alteracoes:
        if not senhaatual or not bcrypt_context.verify(senhaatual, user.senha):
            raise HTTPException(status_code=400, detail="Senha atual incorreta!")
        alteracoes["senha"] = bcrypt_context.hash(alteracoes["senha"])
    for campo, valor in alteracoes.items():
        setattr(user, campo, valor)
    session.commit()
    session.refresh(user)
    return user


@user_router.delete("/usuario/{id}/deletarperfil")
async def ExcluirUsuario(
    id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)
):
    usuario = session.query(Usuario).filter(Usuario.id == id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado!")
    if isinstance(user, Usuario) and user.id != id:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    if isinstance(user, Instrutor) and not user.administrador:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    session.delete(usuario)
    session.commit()
    return {"mensagem": "Usuário excluído com sucesso!"}


@user_router.get("/refresh")
async def RenovarRefreshToken(user: Usuario = Depends(VerificarTokenUsuario)):
    return {
        "refresh_token": CriarRefreshToken(user.id, "usuario"),
        "token_type": "Bearer",
    }
