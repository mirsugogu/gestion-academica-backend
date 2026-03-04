from typing import List, Optional
from app.database.mongo_connection import MongoConnection
from app.models.schemas import EvaluacionCreate, EvaluacionOut
from app.repositories.i_evaluaciones_repository import i_evaluaciones_repository


class evaluaciones_repository(i_evaluaciones_repository):
    """
    Repositorio MongoDB para evaluaciones.
    Las evaluaciones se almacenan como documentos en la colección 'evaluaciones',
    con un campo asignatura_id para relacionarlas con su asignatura.
    Se usa un contador manual (colección 'counters') para generar IDs numéricos
    compatibles con el resto de la aplicación.
    """

    def __init__(self):
        db = MongoConnection().get_connection()
        self.col = db["evaluaciones"]
        self.counters = db["counters"]

    def _next_id(self) -> int:
        """Genera un ID autoincremental para la colección evaluaciones."""
        result = self.counters.find_one_and_update(
            {"_id": "evaluaciones"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"]

    def get_by_asignatura(self, id_asignatura: int) -> List[EvaluacionOut]:
        docs = self.col.find({"asignatura_id": id_asignatura}).sort("id", 1)
        return [
            EvaluacionOut(id=d["id"], nombre=d["nombre"], porcentaje=d["porcentaje"])
            for d in docs
        ]

    def create(self, asignatura_id: int, datos: EvaluacionCreate) -> Optional[EvaluacionOut]:
        try:
            eval_id = self._next_id()
            self.col.insert_one({
                "id": eval_id,
                "asignatura_id": asignatura_id,
                "nombre": datos.nombre,
                "porcentaje": datos.porcentaje
            })
            return EvaluacionOut(id=eval_id, nombre=datos.nombre, porcentaje=datos.porcentaje)
        except Exception as e:
            print(f"Error en MongoDB evaluaciones.create: {e}")
            return None

    def delete_by_asignatura(self, asignatura_id: int) -> bool:
        try:
            self.col.delete_many({"asignatura_id": asignatura_id})
            return True
        except Exception as e:
            print(f"Error en MongoDB evaluaciones.delete_by_asignatura: {e}")
            return False
