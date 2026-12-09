from fastapi import FastAPI

from routers.user_router import user_router
from routers.instructor_router import instructor_router
from routers.training_router import training_router
from routers.sereis_router import series_router
from routers.matriculation_router import matriculation_router
from routers.plan_router import plan_router
from routers.exercise_router import exercise_router
from routers.avaliacao_router import avaliacao_router
from routers.problema_fisico_router import problema_fisico_router
from routers.historico_router import historico_router
from routers.alteracao_router import alteracao_router
from routers.equipment_router import equipment_router

app = FastAPI(title="Forja0.1")

app.include_router(user_router)
app.include_router(instructor_router)
app.include_router(training_router)
app.include_router(series_router)
app.include_router(matriculation_router)
app.include_router(plan_router)
app.include_router(exercise_router)
app.include_router(avaliacao_router)
app.include_router(problema_fisico_router)
app.include_router(historico_router)
app.include_router(alteracao_router)
app.include_router(equipment_router)


@app.get("/")
async def inicio():
    return {"mensagem": "API da academia funcionando!"}
