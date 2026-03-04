from typing import List, Optional
from app.database.mongo_connection import MongoConnection
from app.models.schemas import NotaCreate, NotaUpdate, NotaOut
from app.repositories.i_notas_repository import i_notas_repository


class notas_repository(i_notas_repository):
    """Repositorio MongoDB para notas."""

    def __init__(self):
        db = MongoConnection().get_connection()
        self.col = db["notas"]
        self.counters = db["counters"]

    def _next_id(self) -> int:
        result = self.counters.find_one_and_update(
            {"_id": "notas"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"]

    def create(self, datos: NotaCreate) -> Optional[NotaOut]:
        try:
            nota_id = self._next_id()
            self.col.insert_one({
                "id": nota_id,
                "alumno_id": datos.alumno_id,
                "evaluacion_id": datos.evaluacion_id,
                "calificacion": datos.calificacion
            })
            return NotaOut(
                id=nota_id,
                alumno_id=datos.alumno_id,
                evaluacion_id=datos.evaluacion_id,
                calificacion=datos.calificacion
            )
        except Exception as e:
            print(f"Error en MongoDB notas.create: {e}")
            return None

    def get(self, nota_id: int) -> Optional[NotaOut]:
        doc = self.col.find_one({"id": nota_id})
        if not doc:
            return None
        return NotaOut(
            id=doc["id"],
            alumno_id=doc["alumno_id"],
            evaluacion_id=doc["evaluacion_id"],
            calificacion=doc["calificacion"]
        )

    def get_by_alumno(self, alumno_id: int) -> List[NotaOut]:
        docs = self.col.find({"alumno_id": alumno_id})
        return [
            NotaOut(
                id=d["id"],
                alumno_id=d["alumno_id"],
                evaluacion_id=d["evaluacion_id"],
                calificacion=d["calificacion"]
            ) for d in docs
        ]

    def update(self, nota_id: int, datos: NotaUpdate) -> Optional[NotaOut]:
        result = self.col.update_one(
            {"id": nota_id},
            {"$set": {"calificacion": datos.calificacion}}
        )
        if result.matched_count == 0:
            return None
        return self.get(nota_id)

    def delete(self, nota_id: int) -> bool:
        result = self.col.delete_one({"id": nota_id})
        return result.deleted_count > 0
