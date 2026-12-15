from fastapi import APIRouter, Depends, HTTPException
from models import ProblemaFisico, AvaliacaoFisica, AvaliacaoFisica_ProblemaFisico
from schemas import ProblemaFisicoEntrada
from dependecis import sessao, VerificarTokenInstrutor

problema_fisico_router = APIRouter(tags=["problemas-fisicos"])

@problema_fisico_router.get("/problemas-fisicos")
async def ListarProblemas(session=Depends(sessao)):
    return session.query(ProblemaFisico).all()

@problema_fisico_router.post("/problemas-fisicos", status_code=201)
async def CriarProblema(dados: ProblemaFisicoEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item = ProblemaFisico(descricao=dados.descricao); session.add(item); session.commit(); session.refresh(item); return item

@problema_fisico_router.patch("/problemas-fisicos/{id}")
async def AlterarProblema(id: int, dados: ProblemaFisicoEntrada, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item = session.query(ProblemaFisico).filter(ProblemaFisico.id == id).first()
    if not item: raise HTTPException(status_code=404, detail="Problema físico não encontrado!")
    item.descricao=dados.descricao; session.commit(); session.refresh(item); return item

@problema_fisico_router.delete("/problemas-fisicos/{id}")
async def ExcluirProblema(id: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    item = session.query(ProblemaFisico).filter(ProblemaFisico.id == id).first()
    if not item: raise HTTPException(status_code=404, detail="Problema físico não encontrado!")
    session.delete(item); session.commit(); return {"mensagem": "Problema físico excluído com sucesso!"}

@problema_fisico_router.post("/avaliacoes-fisicas/{id_avaliacao}/problemas/{id_problema}", status_code=201)
async def VincularProblema(id_avaliacao: int, id_problema: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    avaliacao=session.query(AvaliacaoFisica).filter(AvaliacaoFisica.id==id_avaliacao).first()
    problema=session.query(ProblemaFisico).filter(ProblemaFisico.id==id_problema).first()
    if not avaliacao or not problema: raise HTTPException(status_code=404, detail="Avaliação ou problema físico não encontrado!")
    vinculo=session.query(AvaliacaoFisica_ProblemaFisico).filter_by(id_avaliacaofisica=id_avaliacao,id_problemafisico=id_problema).first()
    if vinculo: raise HTTPException(status_code=409, detail="Problema já vinculado a esta avaliação!")
    vinculo=AvaliacaoFisica_ProblemaFisico(id_avaliacaofisica=id_avaliacao,id_problemafisico=id_problema)
    session.add(vinculo); session.commit(); session.refresh(vinculo); return vinculo

@problema_fisico_router.delete("/avaliacoes-fisicas/{id_avaliacao}/problemas/{id_problema}")
async def DesvincularProblema(id_avaliacao: int, id_problema: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    vinculo = session.query(AvaliacaoFisica_ProblemaFisico).filter_by(
        id_avaliacaofisica=id_avaliacao,
        id_problemafisico=id_problema
    ).first()

    if not vinculo:
        raise HTTPException(status_code=404, detail="Vínculo não encontrado!")

    session.delete(vinculo)
    session.commit()

    return {"mensagem": "Problema desvinculado com sucesso!"},

@problema_fisico_router.delete("/avaliacoes-fisicas/{id_avaliacao}/problemas/{id_problema}")
async def DesvincularProblema(id_avaliacao: int, id_problema: int, instrutor=Depends(VerificarTokenInstrutor), session=Depends(sessao)):
    vinculo = session.query(AvaliacaoFisica_ProblemaFisico).filter_by(
        id_avaliacaofisica=id_avaliacao,
        id_problemafisico=id_problema
    ).first()

    if not vinculo:
        raise HTTPException(status_code=404, detail="Vínculo não encontrado!")

    session.delete(vinculo)
    session.commit()

    return {"mensagem": "Problema desvinculado com sucesso!"}