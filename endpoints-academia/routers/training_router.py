from fastapi import HTTPException, APIRouter, Depends
from models import Treino, Instrutor, Usuario, Treino_Exercicio, Treino_Usuario, Series
from schemas import TreinoEntrada, AlterarTreino, TreinoCompletoEntrada, ExercicioTreinoEntrada
from dependecis import sessao, VerificarTokenInstrutor, VerificarTokenUsuarioOuInstrutor
from verifications import VerificarExercicio, VerificarTreino, VerificarTreinoExercicio, VerificarUsuario

training_router = APIRouter(tags=["trainings"])


@training_router.get("/treino", status_code=200)
async def listar_treinos(session = Depends(sessao), instrtutor: Instrutor = Depends(VerificarTokenInstrutor)): 
    treinos = session.query(Treino).all()

    return treinos


@training_router.get("/training/usuer/{id_usuario}", status_code=200)
async def BuscarTreino(id_usuario, user = Depends(VerificarTokenUsuarioOuInstrutor), session = Depends(sessao)):
    if isinstance(user, Usuario):
         if user.id != id_usuario:
              raise HTTPException(status_code=404, detail="Acesso negado!")


    tabelatreino = session.query(Treino).join(Treino_Usuario, Treino_Usuario.id == Treino.id).filter(Treino_Usuario.id_usuario == id_usuario).all()

    return tabelatreino


@training_router.post("/traning", status_code=200)
async def CriarTreino(dados: TreinoEntrada, id_usuario:int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    newtraining = Treino(**dados.model_dump())

    session.add(newtraining)
    session.commit()
    session.refresh(newtraining)

    treino_usuario = Treino_Usuario(newtraining.id, id_usuario)

    session.add(treino_usuario)
    session.commit()

    return newtraining

@training_router.post("/treino/completo", status_code=200)
async def CriarTreinoPadrão(dados: TreinoCompletoEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    try:
        treino = Treino(
            nome=dados.nome,
            objetivo=dados.objetivo,
            descricao=dados.descricao,
            padrao=True
        )

        session.add(treino)
        session.flush()

        for exercicios_dados in dados.exercicios:
            exercicio = VerificarExercicio(exercicios_dados.id_exercicio, session)

            if not exercicio:
                raise HTTPException(status_code=400, detail="Excercicio não encontrado!")

            treino_exercicio = Treino_Exercicio(id_treino= treino.id, id_exercicio= exercicio.id)

            session.add(treino_exercicio)
            session.flush()

            for serie_dados in exercicios_dados.series:
                 
                serie = Series(**serie_dados.model_dump())

                session.add(serie)

        session.commit()
        session.refresh(treino)


        return {
            "mensagem": "Treino padrão criado com sucesso!",
            "treino": treino.id
        }

    except Exception:
        session.rollback()
        raise

@training_router.post("/treino/personalizado/{id_usuario}", status_code=200)
async def CriarTreinoPersonalizado(dados: TreinoCompletoEntrada, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    try:
        treino = Treino(
            nome=dados.nome,
            objetivo=dados.objetivo,
            descricao=dados.descricao,
            padrao=False
        )

        session.add(treino)
        session.flush()

        for exercicios_dados in dados.exercicios:
            exercicio = VerificarExercicio(exercicios_dados.id_exercicio, session)

            if not exercicio:
                raise HTTPException(status_code=400, detail="Excercicio não encontrado!")

            treino_exercicio = Treino_Exercicio(id_treino= treino.id, id_exercicio= exercicio.id)

            session.add(treino_exercicio)
            session.flush()

            for serie_dados in exercicios_dados.series:
                
                serie = Series(**serie_dados.model_dump())

                session.add(serie)

        session.commit()
        session.refresh(treino)


        return {
            "mensagem": "Treino padrão criado com sucesso!",
            "treino": treino.id
        }

    except Exception:
        session.rollback()
        raise

@training_router.post("/treino/padrao/{id_treino}/atribuir/{id_usuario}", status_code=200)
async def AtribuirTreino(id_usuario, id_treino, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    user = VerificarUsuario(id_usuario, session)
    treino = VerificarTreino(id_treino, session)

    if not user:
         raise HTTPException(status_code=404, detail="Usuario não encontrado!")
    elif not treino:
         raise  HTTPException(status_code=404, detail="Treino não encontrado!")

    novotreino = Treino(nome= treino.nome, objetivo= treino.objetivo, padrao=False, descricao= treino.descricao)

    treino_aluno = Treino_Usuario(novotreino.id, user.id)

    session.add(novotreino)
    session.add(treino_aluno)
    session.refresh(novotreino)

    return novotreino

@training_router.post("/training/{id_treino}/exercise/{id_exercicio}", status_code=200)
async def RelacionarExercicio(id_treino: int, id_exercicio: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session =Depends(sessao)):
    treino_exercicio = Treino_Exercicio(id_treino, id_exercicio)

    session.add(treino_exercicio)
    session.commit()
    session.refresh(treino_exercicio)

    return treino_exercicio

@training_router.patch("/training/{id}/alteratreino", status_code=200)
async def AlterarTreino(id: int,dados: AlterarTreino, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id, session)
    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        setattr(treino, campo, valor)

    session.commit()

    session.refresh(treino)

    return treino

@training_router.post("/training/{id_treino}/exrcicio/{id_exercicio}")
async def AdicionarExercicio(id_treino: int, id_exercicio: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id_treino, session)
    exercicio = VerificarExercicio(id_exercicio, session)

    if not treino or not exercicio:
            raise HTTPException(status_code=404, detail="Adicione treino e exericios validos!")

    elif VerificarTreinoExercicio(id_treino, id_exercicio, session):
            raise HTTPException(status_code=409, detail="Exercico já existe neste treino!")
    
    treinoexercicio = Treino_Exercicio(id_treino= id_treino, id_exercicio= id_exercicio)


    session.add(treinoexercicio)
    session.commit()
    session.refresh(treinoexercicio)

    return treinoexercicio

@training_router.delete("/training/{id_treino}/exrcicio/{id_exercicio}")
async def ExcluirExercicio(id_treino: int, id_exercicio: int, instrutor: Instrutor = Depends(VerificarTokenInstrutor), session = Depends(sessao)):
    treino = VerificarTreino(id_treino, session)
    exercicio = VerificarExercicio(id_exercicio, session)

    if not treino or not exercicio:
        raise HTTPException(status_code=404, detail="Adicione treino e exericios validos!")

    treinoexercicio = VerificarTreinoExercicio(id_treino, id_exercicio, session)

    if not treinoexercicio:
            raise HTTPException(status_code=409, detail="Exercico não existe neste treino!")

    session.delete(treinoexercicio)
    session.commit()

    return{"Exercicio removido do treino com sucesso!"}



    