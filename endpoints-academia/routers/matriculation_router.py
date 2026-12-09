from datetime import date
from dateutil.relativedelta import relativedelta
from fastapi import APIRouter, Depends, HTTPException

from models import Matricula, Usuario, Instrutor, Plano
from schemas import MatriculaEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor, VerificarTokenUsuario

matriculation_router = APIRouter(tags=["matriculation"])


@matriculation_router.get("/matriculation")
async def ListarMatriculas(
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    return session.query(Matricula).all()


@matriculation_router.get("/matriculation/{id}")
async def BuscarMatricula(
    id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)
):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()
    if not matricula:
        raise HTTPException(status_code=404, detail="Matrícula não encontrada!")
    if isinstance(user, Usuario) and user.id != matricula.id_usuario:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    return matricula


@matriculation_router.get("/matriculation/status/{status}")
async def BuscarStatus(
    status: str, instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    return session.query(Matricula).filter(Matricula.status == status).all()


@matriculation_router.post("/matriculation", status_code=201)
async def CriarMatricula(
    dados: MatriculaEntrada,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    if session.query(Matricula).filter(Matricula.id_usuario == dados.id_usuario).first():
        raise HTTPException(status_code=409, detail="Usuário já possui matrícula!")
    plano = session.query(Plano).filter(Plano.id == dados.id_plano).first()
    if not plano:
        raise HTTPException(status_code=404, detail="Plano não encontrado!")
    usuario = session.query(Usuario).filter(Usuario.id == dados.id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado!")
    hoje = date.today()
    try:
        duracao_meses = int(plano.duracao)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="A duração do plano deve ser informada em meses.")
    matricula = Matricula(
        id_usuario=dados.id_usuario,
        id_plano=dados.id_plano,
        data_inicio=hoje,
        data_vencimento=hoje + relativedelta(months=duracao_meses),
        status=dados.status or "ativo",
    )
    session.add(matricula)
    session.commit()
    session.refresh(matricula)
    return matricula


@matriculation_router.patch("/matriculation/{id}/renovar")
async def Renovar(
    id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()
    if not matricula:
        raise HTTPException(status_code=404, detail="Matrícula não encontrada!")
    plano = session.query(Plano).filter(Plano.id == matricula.id_plano).first()
    meses = int(plano.duracao)
    base = max(date.today(), matricula.data_vencimento or date.today())
    matricula.data_inicio = date.today()
    matricula.data_vencimento = base + relativedelta(months=meses)
    matricula.data_pagamento = date.today()
    matricula.status = "ativo"
    session.commit()
    session.refresh(matricula)
    return matricula


@matriculation_router.get("/matriculation/{id}/vencimento")
async def Vencimento(
    id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)
):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()
    if not matricula:
        raise HTTPException(status_code=404, detail="Matrícula não encontrada!")
    if isinstance(user, Usuario) and user.id != matricula.id_usuario:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    dias_restantes = (matricula.data_vencimento - date.today()).days
    if dias_restantes < 0:
        matricula.status = "Vencido"
    elif dias_restantes <= 5:
        matricula.status = "Vencendo"
    else:
        matricula.status = "ativo"
    session.commit()
    session.refresh(matricula)
    return {"matricula": matricula, "dias_restantes": dias_restantes}


@matriculation_router.patch("/matriculation/{id}/cancelar")
async def CancelarMatricula(
    id: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()
    if not matricula:
        raise HTTPException(status_code=404, detail="Matrícula não encontrada!")
    matricula.status = "Cancelado"
    session.commit()
    session.refresh(matricula)
    return matricula


@matriculation_router.delete("/matriculation/{id}")
async def ExcluirMatricula(
    id: int, user: Usuario = Depends(VerificarTokenUsuario), session=Depends(sessao)
):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()
    if not matricula:
        raise HTTPException(status_code=404, detail="A matrícula não existe!")
    if matricula.id_usuario != user.id:
        raise HTTPException(status_code=403, detail="Acesso negado!")
    session.delete(matricula)
    session.commit()
    return {"mensagem": "Matrícula excluída com sucesso!"}
