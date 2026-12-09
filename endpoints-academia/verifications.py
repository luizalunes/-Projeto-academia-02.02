from fastapi import HTTPException
from models import Instrutor, Usuario, Treino, Exercicio, Treino_Exercicio, Matricula, Series

def VerificarExcluir(id: int, instrutor: Instrutor | None = None, user: Usuario | None = None):
    if instrutor:
        if instrutor.administrador == False and id:
            raise HTTPException(status_code=404, detail= "Acesso negado")

    elif user:
        if user.id != id:
            raise HTTPException(status_code=404, detail= "Acesso negado")

    elif not user and not instrutor:
        raise HTTPException(status_code=404, detail= "Envie um usuario ou instrutor")

    return True

def VerificarTreino(id, session):
    treino = session.query(Treino).filter(Treino.id == id).first()

    return treino

def VerificarExercicio(id, session):
    exercicio = session.query(Exercicio).filter(Exercicio.id ==  id).first()

    return exercicio

def VerificarTreinoExercicio(id_treino, id_exercicio, session):
    treinoexercicio = session.query(Treino_Exercicio).filter(Treino_Exercicio.id_treino == id_treino, Treino_Exercicio.id_exercicio == id_exercicio).first()

    return treinoexercicio

def VerificarMatricula(id, session):
    matricula = session.query(Matricula).filter(Matricula.id == id).first()

    return matricula

def VerificarUsuario(id, session):
    usuario = session.query(Usuario).filter(Usuario.id == id).first()

    return usuario

def VerificarInstrutor(id, session):
    instrutor = session.query(Instrutor).filter(Instrutor.id == id).first()

    return instrutor

def VerificarSerie(id, session):
    serie = session.query(Series).filter(Series.id == id).first()
    
    return serie