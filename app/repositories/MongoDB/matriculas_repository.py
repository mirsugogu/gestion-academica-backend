from typing import List, Optional
from app.database.mongo_connection import MongoConnection
from app.models.schemas import MatriculaCreate, MatriculaOut
from app.repositories.i_matriculas_repository import i_matriculas_repository


class matriculas_repository(i_matriculas_repository):
    """Repositorio MongoDB para matrículas."""

    def __init__(self):
        db = MongoConnection().get_connection()
        self.col = db["matriculas"]
        self.counters = db["counters"]

    def _next_id(self) -> int:
        result = self.counters.find_one_and_update(
            {"_id": "matriculas"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"]

    def create(self, datos: MatriculaCreate) -> Optional[MatriculaOut]:
        # Evitar duplicados
        existing = self.col.find_one({
            "alumno_id": datos.alumno_id,
            "asignatura_id": datos.asignatura_id
        })
        if existing:
            return None
        try:
            mat_id = self._next_id()
            self.col.insert_one({
                "id": mat_id,
                "alumno_id": datos.alumno_id,
                "asignatura_id": datos.asignatura_id
            })
            return MatriculaOut(id=mat_id, alumno_id=datos.alumno_id, asignatura_id=datos.asignatura_id)
        except Exception as e:
            print(f"Error en MongoDB matriculas.create: {e}")
            return None

    def get_asignaturas_por_alumno(self, alumno_id: int) -> List[int]:
        docs = self.col.find({"alumno_id": alumno_id})
        return [d["asignatura_id"] for d in docs]

    def delete(self, alumno_id: int, asignatura_id: int) -> bool:
        result = self.col.delete_one({"alumno_id": alumno_id, "asignatura_id": asignatura_id})
        return result.deleted_count > 0
