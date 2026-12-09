from sqlalchemy.orm import sessionmaker
from fastapi import Depends, HTTPException
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from dateutil.relativedelta import relativedelta

from models import db, Usuario, Instrutor
from config import ALGORITHM, ACESS_TOKEN_EXPIREM, SECRET_KEY, oauth2_instrutor, oauth2_usuario
from verifications import VerificarUsuario, VerificarInstrutor


def sessao():
    Session = sessionmaker(bind=db)
    session = Session()
    try:
        yield session
    finally:
        session.close()


def CriarAccessToken(id_usuario, tipo):
    expiracao = datetime.now(timezone.utc) + timedelta(minutes=ACESS_TOKEN_EXPIREM)
    dados = {"sub": str(id_usuario), "tipo": tipo, "exp": expiracao}
    return jwt.encode(dados, SECRET_KEY, algorithm=ALGORITHM)


def CriarRefreshToken(id_usuario, tipo="usuario"):
    expiracao = datetime.now(timezone.utc) + relativedelta(days=REFRESH_TOKEN_EXPIREM)
    dados = {"sub": str(id_usuario), "tipo": tipo, "exp": expiracao}
    return jwt.encode(dados, SECRET_KEY, algorithm=ALGORITHM)


def VerificarTokenUsuario(token: str = Depends(oauth2_usuario), session=Depends(sessao)):
    try:
        dados = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id_usuario = int(dados.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Acesso negado!")
    usuario = session.query(Usuario).filter(Usuario.id == id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario


def VerificarTokenInstrutor(token: str = Depends(oauth2_instrutor), session=Depends(sessao)):
    try:
        dados = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id_instrutor = int(dados.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Acesso negado!")
    instrutor = session.query(Instrutor).filter(Instrutor.id == id_instrutor).first()
    if not instrutor:
        raise HTTPException(status_code=404, detail="Instrutor não encontrado")
    return instrutor


def VerificarTokenUsuarioOuInstrutor(
    token_usuario: str = Depends(oauth2_usuario),
    token_instrutor: str = Depends(oauth2_instrutor),
    session=Depends(sessao),
):
    token = token_instrutor or token_usuario
    try:
        dados = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        identificador = int(dados.get("sub"))
        tipo = dados.get("tipo")
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Acesso negado!")

    if tipo == "usuario":
        pessoa = VerificarUsuario(identificador, session)
    elif tipo == "instrutor":
        pessoa = VerificarInstrutor(identificador, session)
    else:
        pessoa = None

    if not pessoa:
        raise HTTPException(status_code=404, detail="Usuário ou instrutor não encontrado!")
    return pessoa
