from fastapi import APIRouter, Depends, HTTPException
from models import Alteracao_Treino, Treino
from schemas import AlteracaoTreinoEntrada
from dependecis import sessao, VerificarTokenInstrutor

alteracao_router = APIRouter(tags=["alteracoes-de-treino"])

@alteracao_router.get("/alteracoes-treino")
async def ListarAlteracoes(id_treino: int | None = None, session=Depends(sessao), instrutor=Depends(VerificarTokenInstrutor)):
    consulta=session.query(Alteracao_Treino)
    if id_treino is not None: consulta=consulta.filter(Alteracao_Treino.id_treino==id_treino)
    return consulta.order_by(Alteracao_Treino.data_alteracao.desc()).all()

@alteracao_router.post("/alteracoes-treino", status_code=201)
async def RegistrarAlteracao(dados: AlteracaoTreinoEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    if not session.query(Treino).filter(Treino.id==dados.id_treino).first(): raise HTTPException(status_code=404, detail="Treino não encontrado!")
    item=Alteracao_Treino(id_treino=dados.id_treino,id_instrutor=instrutor.id)
    session.add(item); session.commit(); session.refresh(item); return item

@alteracao_router.delete("/alteracoes-treino/{id}")
async def ExcluirAlteracao(id: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item=session.query(Alteracao_Treino).filter(Alteracao_Treino.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Alteração não encontrada!")
    if not instrutor.administrador and item.id_instrutor != instrutor.id: raise HTTPException(status_code=403, detail="Acesso negado!")
    session.delete(item); session.commit(); return {"mensagem": "Alteração excluída com sucesso!"}
