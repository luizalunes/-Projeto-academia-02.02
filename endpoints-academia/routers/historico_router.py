from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from models import HistoricoTreino, Usuario, Treino
from schemas import HistoricoTreinoEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor

historico_router = APIRouter(tags=["historico-de-treinos"])

@historico_router.get("/historico-treinos")
async def ListarHistorico(id_usuario: int | None = None, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):
    consulta=session.query(HistoricoTreino)
    if isinstance(user, Usuario): consulta=consulta.filter(HistoricoTreino.id_usuario==user.id)
    elif id_usuario is not None: consulta=consulta.filter(HistoricoTreino.id_usuario==id_usuario)
    return consulta.order_by(HistoricoTreino.data_realizacao.desc()).all()

@historico_router.get("/historico-treinos/{id}")
async def BuscarRegistro(id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):
    item=session.query(HistoricoTreino).filter(HistoricoTreino.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Registro não encontrado!")
    if isinstance(user, Usuario) and item.id_usuario != user.id: raise HTTPException(status_code=403, detail="Acesso negado!")
    return item


@historico_router.post("/historico-treinos", status_code=201)
async def RegistrarTreino(dados: HistoricoTreinoEntrada, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):
    if isinstance(user, Usuario) and user.id != dados.id_usuario: raise HTTPException(status_code=403, detail="Acesso negado!")
    if not session.query(Usuario).filter(Usuario.id==dados.id_usuario).first(): raise HTTPException(status_code=404, detail="Aluno não encontrado!")
    if not session.query(Treino).filter(Treino.id==dados.id_treino).first(): raise HTTPException(status_code=404, detail="Treino não encontrado!")
    valores=dados.model_dump(); valores["data_realizacao"] = valores.get("data_realizacao") or date.today()
    item=HistoricoTreino(**valores); session.add(item); session.commit(); session.refresh(item); return item

@historico_router.delete("/historico-treinos/{id}")
async def ExcluirRegistro(id: int, user=Depends(VerificarTokenUsuarioOuInstrutor), session=Depends(sessao)):
    item=session.query(HistoricoTreino).filter(HistoricoTreino.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Registro não encontrado!")
    if isinstance(user, Usuario) and user.id != item.id_usuario: raise HTTPException(status_code=403, detail="Acesso negado!")
    session.delete(item); session.commit(); return {"mensagem": "Registro do histórico excluído com sucesso!"}
