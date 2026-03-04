from typing import List, Optional
from app.database.mongo_connection import MongoConnection
from app.models.schemas import AlumnoCreate, AlumnoOut
from app.repositories.i_alumnos_repository import i_alumnos_repository


class alumnos_repository(i_alumnos_repository):
    """
    Repositorio MongoDB para alumnos.
    Cada documento tiene un campo 'id' numérico autoincremental
    para ser compatible con el contrato de la interfaz.
    """

    def __init__(self):
        db = MongoConnection().get_connection()
        self.col = db["alumnos"]
        self.counters = db["counters"]

    def _next_id(self) -> int:
        result = self.counters.find_one_and_update(
            {"_id": "alumnos"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"]

    def create(self, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        try:
            alumno_id = self._next_id()
            self.col.insert_one({
                "id": alumno_id,
                "nombre": datos.nombre,
                "apellidos": datos.apellidos
            })
            return AlumnoOut(id=alumno_id, nombre=datos.nombre, apellidos=datos.apellidos)
        except Exception as e:
            print(f"Error en MongoDB alumnos.create: {e}")
            return None

    def get(self, alumno_id: int) -> Optional[AlumnoOut]:
        doc = self.col.find_one({"id": alumno_id})
        if not doc:
            return None
        return AlumnoOut(id=doc["id"], nombre=doc["nombre"], apellidos=doc["apellidos"])

    def getAll(self) -> List[AlumnoOut]:
        docs = self.col.find().sort([("apellidos", 1), ("nombre", 1)])
        return [AlumnoOut(id=d["id"], nombre=d["nombre"], apellidos=d["apellidos"]) for d in docs]

    def update(self, alumno_id: int, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        result = self.col.update_one(
            {"id": alumno_id},
            {"$set": {"nombre": datos.nombre, "apellidos": datos.apellidos}}
        )
        if result.matched_count == 0:
            return None
        return AlumnoOut(id=alumno_id, nombre=datos.nombre, apellidos=datos.apellidos)

    def delete(self, alumno_id: int) -> bool:
        result = self.col.delete_one({"id": alumno_id})
        return result.deleted_count > 0
