from fastapi import FastAPI
from app.database.connection_factory import ConnectionFactory
from app.controllers.AsignaturaController import AsignaturaController


app = FastAPI()

@app.get("/asignaturas")
def get_asignaturas():
    #devuelve todas las asignaturas
    controller= AsignaturaController()
    return controller.get_asignaturas()

@app.post("/asignaturas")
def post_asignaturas():
    #guardar asignatura
    pass

@app.put("/asignaturas/{id}")
def put_asignaturas(id: int):
    #modificar asignatura
    pass

@app.delete("/asignaturas/{id}")
def delete_asignaturas(id: int):
    #eliminar asignatura
    pass
