from fastapi import APIRouter, Depends, HTTPException
from models import Equipamento, Exercicio, Exercicio_Equipamento
from schemas import EquipamentoEntrada
from dependecis import sessao, VerificarTokenInstrutor

equipment_router = APIRouter(tags=["equipamentos"])

@equipment_router.get("/equipamentos")
async def ListarEquipamentos(session=Depends(sessao)):
    return session.query(Equipamento).all()

@equipment_router.get("/equipamentos/{id}")
async def BuscarEquipamento(id: int, session=Depends(sessao)):
    item=session.query(Equipamento).filter(Equipamento.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Equipamento não encontrado!")
    return item

@equipment_router.post("/equipamentos", status_code=201)
async def CriarEquipamento(dados: EquipamentoEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item=Equipamento(**dados.model_dump()); session.add(item); session.commit(); session.refresh(item); return item

@equipment_router.patch("/equipamentos/{id}")
async def AlterarEquipamento(id: int, dados: EquipamentoEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item=session.query(Equipamento).filter(Equipamento.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Equipamento não encontrado!")
    for campo,valor in dados.model_dump(exclude_unset=True).items(): setattr(item,campo,valor)
    session.commit(); session.refresh(item); return item

@equipment_router.delete("/equipamentos/{id}")
async def ExcluirEquipamento(id: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item=session.query(Equipamento).filter(Equipamento.id==id).first()
    if not item: raise HTTPException(status_code=404, detail="Equipamento não encontrado!")
    session.delete(item); session.commit(); return {"mensagem": "Equipamento excluído com sucesso!"}

@equipment_router.post("/exercicios/{id_exercicio}/equipamentos/{id_equipamento}", status_code=201)
async def VincularEquipamento(id_exercicio: int, id_equipamento: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    exercicio=session.query(Exercicio).filter(Exercicio.id==id_exercicio).first()
    equipamento=session.query(Equipamento).filter(Equipamento.id==id_equipamento).first()
    if not exercicio or not equipamento: raise HTTPException(status_code=404, detail="Exercício ou equipamento não encontrado!")
    existente=session.query(Exercicio_Equipamento).filter_by(id_exercicio=id_exercicio,id_equipamento=id_equipamento).first()
    if existente: raise HTTPException(status_code=409, detail="Equipamento já vinculado ao exercício!")
    vinculo=Exercicio_Equipamento(id_exercicio=id_exercicio,id_equipamento=id_equipamento); session.add(vinculo); session.commit(); session.refresh(vinculo); return vinculo

@equipment_router.get("/exercicios/{id_exercicio}/equipamentos")
async def EquipamentosDoExercicio(id_exercicio: int, session=Depends(sessao)):
    if not session.query(Exercicio).filter(Exercicio.id==id_exercicio).first(): raise HTTPException(status_code=404, detail="Exercício não encontrado!")
    return session.query(Equipamento).join(Exercicio_Equipamento).filter(Exercicio_Equipamento.id_exercicio==id_exercicio).all()
