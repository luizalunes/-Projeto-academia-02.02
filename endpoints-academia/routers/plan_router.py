from fastapi import APIRouter, Depends, HTTPException

from models import Plano, Instrutor
from schemas import PlanoEntrada, PlanoAtualizar
from dependecis import sessao, VerificarTokenInstrutor

plan_router = APIRouter(tags=["plans"])


@plan_router.get("/plans")
async def ListarPlanos(session=Depends(sessao)):
    return session.query(Plano).all()


@plan_router.get("/plans/{id}")
async def BuscarPlano(id: int, session=Depends(sessao)):
    plano = session.query(Plano).filter(Plano.id == id).first()
    if plano is None:
        raise HTTPException(status_code=404, detail="Plano não encontrado!")
    return plano


@plan_router.post("/plans", status_code=201)
async def CriarPlano(
    dados: PlanoEntrada,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    novo_plano = Plano(**dados.model_dump())
    session.add(novo_plano)
    session.commit()
    session.refresh(novo_plano)
    return novo_plano


@plan_router.patch("/plans/{id}")
async def AlterarPlano(
    id: int,
    dados: PlanoAtualizar,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    plano = session.query(Plano).filter(Plano.id == id).first()
    if plano is None:
        raise HTTPException(status_code=404, detail="Plano não encontrado!")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(plano, campo, valor)

    session.commit()
    session.refresh(plano)
    return plano


@plan_router.delete("/plans/{id}")
async def ExcluirPlano(
    id: int,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    plano = session.query(Plano).filter(Plano.id == id).first()
    if plano is None:
        raise HTTPException(status_code=404, detail="Plano não encontrado!")
    if plano.matricula:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir um plano que possui matrículas.",
        )

    session.delete(plano)
    session.commit()
    return {"mensagem": "Plano excluído com sucesso!"}
