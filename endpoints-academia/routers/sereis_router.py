from fastapi import APIRouter, Depends, HTTPException
from models import Treino_Exercicio, Series, Instrutor, Usuario, Treino, Treino_Usuario
from schemas import SeriesEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor
from verifications import VerificarSerie

series_router = APIRouter(tags=["series"])


@series_router.get("/series")
async def ListarSeries(id_treino_exercicio: int | None = None, session=Depends(sessao)):
    consulta = session.query(Series)
    if id_treino_exercicio is not None:
        consulta = consulta.filter(Series.id_treino_exercicio == id_treino_exercicio)
    return consulta.all()


@series_router.post("/series", status_code=201)
async def CriarSeries(
    dados: SeriesEntrada,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    treino_exercicio = session.query(Treino_Exercicio).filter(
        Treino_Exercicio.id == dados.id_treino_exercicio
    ).first()
    if not treino_exercicio:
        raise HTTPException(status_code=404, detail="Relação treino/exercício não encontrada!")
    criadas = []
    for numero in range(1, dados.numero + 1):
        serie = Series(numero=numero, peso=dados.peso, id_treino_exercicio=dados.id_treino_exercicio)
        session.add(serie)
        criadas.append(serie)
    session.commit()
    for serie in criadas:
        session.refresh(serie)
    return criadas


@series_router.patch("/series/{id_serie}/peso")
async def AlterarPeso(
    id_serie: int, peso: float,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    serie = VerificarSerie(id_serie, session)
    if not serie:
        raise HTTPException(status_code=404, detail="Série não encontrada!")
    serie.peso = peso
    session.commit()
    session.refresh(serie)
    return serie


@series_router.delete("/series/{id}")
async def ExcluirSerie(
    id: int,
    instrutor: Instrutor = Depends(VerificarTokenInstrutor),
    session=Depends(sessao),
):
    serie = VerificarSerie(id, session)
    if not serie:
        raise HTTPException(status_code=404, detail="Série não encontrada!")
    relacionadas = session.query(Series).filter(
        Series.id_treino_exercicio == serie.id_treino_exercicio,
        Series.numero > serie.numero,
    ).all()
    for item in relacionadas:
        item.numero -= 1
    session.delete(serie)
    session.commit()
    return {"mensagem": "Série excluída com sucesso!"}
