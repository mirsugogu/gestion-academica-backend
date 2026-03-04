from typing import List, Optional
from app.database.mongo_connection import MongoConnection
from app.repositories.MongoDB.evaluaciones_repository import evaluaciones_repository
from app.models.schemas import (
    AsignaturaCreate, AsignaturaOut,
    DetalleAsignaturaAlumnos, AlumnoConNotas, NotaDetalle
)
from app.repositories.i_asignaturas_repository import i_asignaturas_repository


class asignaturas_repository(i_asignaturas_repository):
    """
    Repositorio MongoDB para asignaturas.
    Las relaciones se resuelven consultando las colecciones matriculas,
    evaluaciones y notas (enfoque referencial, no embebido), para
    mantener coherencia con el modelo relacional del resto de backends.
    """

    def __init__(self):
        db = MongoConnection().get_connection()
        self.col = db["asignaturas"]
        self.counters = db["counters"]
        self.matriculas_col = db["matriculas"]
        self.alumnos_col = db["alumnos"]
        self.notas_col = db["notas"]
        self.eval_repo = evaluaciones_repository()

    def _next_id(self) -> int:
        result = self.counters.find_one_and_update(
            {"_id": "asignaturas"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"]

    def create(self, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        try:
            asig_id = self._next_id()
            self.col.insert_one({"id": asig_id, "nombre": datos.nombre})
            evaluaciones_creadas = []
            for eval_item in datos.evaluaciones:
                nueva = self.eval_repo.create(asig_id, eval_item)
                if nueva:
                    evaluaciones_creadas.append(nueva)
            return AsignaturaOut(id=asig_id, nombre=datos.nombre, evaluaciones=evaluaciones_creadas)
        except Exception as e:
            print(f"Error en MongoDB asignaturas.create: {e}")
            return None

    def get(self, asig_id: int) -> Optional[AsignaturaOut]:
        doc = self.col.find_one({"id": asig_id})
        if not doc:
            return None
        evals = self.eval_repo.get_by_asignatura(asig_id)
        return AsignaturaOut(id=doc["id"], nombre=doc["nombre"], evaluaciones=evals)

    def getAll(self) -> List[AsignaturaOut]:
        docs = self.col.find().sort("id", 1)
        resultado = []
        for doc in docs:
            evals = self.eval_repo.get_by_asignatura(doc["id"])
            resultado.append(AsignaturaOut(id=doc["id"], nombre=doc["nombre"], evaluaciones=evals))
        return resultado

    def update(self, asig_id: int, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        result = self.col.update_one({"id": asig_id}, {"$set": {"nombre": datos.nombre}})
        if result.matched_count == 0:
            return None
        self.eval_repo.delete_by_asignatura(asig_id)
        for eval_item in datos.evaluaciones:
            self.eval_repo.create(asig_id, eval_item)
        return self.get(asig_id)

    def delete(self, asig_id: int) -> bool:
        # Borramos en cascada: evaluaciones, matrículas asociadas
        self.eval_repo.delete_by_asignatura(asig_id)
        self.matriculas_col.delete_many({"asignatura_id": asig_id})
        result = self.col.delete_one({"id": asig_id})
        return result.deleted_count > 0

    def get_alumnos_con_notas(self, asignatura_id: int) -> Optional[DetalleAsignaturaAlumnos]:
        try:
            asig_doc = self.col.find_one({"id": asignatura_id})
            if not asig_doc:
                return None

            # Alumnos matriculados en esta asignatura
            matriculas = list(self.matriculas_col.find({"asignatura_id": asignatura_id}))
            if not matriculas:
                return DetalleAsignaturaAlumnos(
                    asignatura_id=asignatura_id,
                    nombre_asignatura=asig_doc["nombre"],
                    alumnos=[]
                )

            alumno_ids = [m["alumno_id"] for m in matriculas]
            # Evaluaciones de la asignatura
            evaluaciones = self.eval_repo.get_by_asignatura(asignatura_id)

            alumnos_map = {}
            for alumno_id in alumno_ids:
                alumno_doc = self.alumnos_col.find_one({"id": alumno_id})
                if not alumno_doc:
                    continue
                nombre_completo = f"{alumno_doc['nombre']} {alumno_doc['apellidos']}"
                notas_list = []
                for ev in evaluaciones:
                    nota_doc = self.notas_col.find_one(
                        {"alumno_id": alumno_id, "evaluacion_id": ev.id}
                    )
                    notas_list.append(NotaDetalle(
                        evaluacion_id=ev.id,
                        evaluacion_nombre=ev.nombre,
                        calificacion=nota_doc["calificacion"] if nota_doc else None
                    ))
                alumnos_map[alumno_id] = AlumnoConNotas(
                    alumno_id=alumno_id,
                    nombre_completo=nombre_completo,
                    notas=notas_list
                )

            return DetalleAsignaturaAlumnos(
                asignatura_id=asignatura_id,
                nombre_asignatura=asig_doc["nombre"],
                alumnos=list(alumnos_map.values())
            )
        except Exception as e:
            print(f"Error en MongoDB asignaturas.get_alumnos_con_notas: {e}")
            return None
