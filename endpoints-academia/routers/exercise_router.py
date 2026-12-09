from fastapi import APIRouter, Depends, HTTPException

from models import Exercicio, Instrutor
from schemas import ExercicioEntrada, ExercicioAtualizar
from dependecis import sessao, VerificarTokenInstrutor

exercise_router = APIRouter(tags=["exercises"])


@exercise_router.get("/exercises")
async def ListarExercicios(
    nome: str | None = None,
    grupo: str | None = None,
    session=Depends(sessao),
):
    consulta = session.query(Exercicio)
    if nome:
        consulta = consulta.filter(Exercicio.nome.ilike(f"%{nome}%"))
    if grupo:
        consulta = consulta.filter(Exercicio.grupo.ilike(f"%{grupo}%"))
    return consulta.all()


@exercise_router.get("/exercises/{id}")
async def BuscarExercicio(id: int, session=Depends(sessao)):
    exercicio = session.query(Exercicio).filter(Exercicio.id == id).first()
    if exercicio is None:
        raise HTTPException(status_code=404, detail="Exercício não encontrado!")
    return exercicio


@exercise_router.post("/exercises", status_code=201)
async def CriarExercicio(
    dados: ExercicioEntrada,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    novo_exercicio = Exercicio(**dados.model_dump())
    session.add(novo_exercicio)
    session.commit()
    session.refresh(novo_exercicio)
    return novo_exercicio


@exercise_router.patch("/exercises/{id}")
async def AlterarExercicio(
    id: int,
    dados: ExercicioAtualizar,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    exercicio = session.query(Exercicio).filter(Exercicio.id == id).first()
    if exercicio is None:
        raise HTTPException(status_code=404, detail="Exercício não encontrado!")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(exercicio, campo, valor)

    session.commit()
    session.refresh(exercicio)
    return exercicio


@exercise_router.delete("/exercises/{id}")
async def ExcluirExercicio(
    id: int,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    exercicio = session.query(Exercicio).filter(Exercicio.id == id).first()
    if exercicio is None:
        raise HTTPException(status_code=404, detail="Exercício não encontrado!")
    if exercicio.treino_exercicio:
        raise HTTPException(
            status_code=409,
            detail="Remova o exercício dos treinos antes de excluí-lo.",
        )

    session.delete(exercicio)
    session.commit()
    return {"mensagem": "Exercício excluído com sucesso!"}
