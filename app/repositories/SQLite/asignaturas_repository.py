import sqlite3
from typing import List, Optional
from app.database.sqlite_connection import SQLiteConnection
from app.repositories.SQLite.evaluaciones_repository import evaluaciones_repository
from app.models.schemas import (
    AsignaturaCreate, AsignaturaOut,
    DetalleAsignaturaAlumnos, AlumnoConNotas, NotaDetalle
)
from app.repositories.i_asignaturas_repository import i_asignaturas_repository


class asignaturas_repository(i_asignaturas_repository):
    """Repositorio SQLite para asignaturas."""

    def __init__(self):
        self.db = SQLiteConnection()
        self.eval_repo = evaluaciones_repository()

    def create(self, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO asignaturas (nombre) VALUES (?);", (datos.nombre,))
            conn.commit()
            asignatura_id = cursor.lastrowid

            evaluaciones_creadas = []
            for eval_item in datos.evaluaciones:
                nueva = self.eval_repo.create(asignatura_id, eval_item)
                if nueva:
                    evaluaciones_creadas.append(nueva)

            return AsignaturaOut(id=asignatura_id, nombre=datos.nombre, evaluaciones=evaluaciones_creadas)
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite asignaturas.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, asig_id: int) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, nombre FROM asignaturas WHERE id = ?;", (asig_id,))
            row = cursor.fetchone()
            if not row:
                return None
            evals = self.eval_repo.get_by_asignatura(asig_id)
            return AsignaturaOut(id=row["id"], nombre=row["nombre"], evaluaciones=evals)
        except sqlite3.Error as e:
            print(f"Error en SQLite asignaturas.get: {e}")
            return None
        finally:
            cursor.close()

    def getAll(self) -> List[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, nombre FROM asignaturas ORDER BY id;")
            rows = cursor.fetchall()
            resultado = []
            for row in rows:
                evals = self.eval_repo.get_by_asignatura(row["id"])
                resultado.append(AsignaturaOut(id=row["id"], nombre=row["nombre"], evaluaciones=evals))
            return resultado
        except sqlite3.Error as e:
            print(f"Error en SQLite asignaturas.getAll: {e}")
            return []
        finally:
            cursor.close()

    def update(self, asig_id: int, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE asignaturas SET nombre = ? WHERE id = ?;", (datos.nombre, asig_id))
            conn.commit()
            if cursor.rowcount == 0:
                return None
            # Reemplazamos las evaluaciones
            self.eval_repo.delete_by_asignatura(asig_id)
            for eval_item in datos.evaluaciones:
                self.eval_repo.create(asig_id, eval_item)
            return self.get(asig_id)
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite asignaturas.update: {e}")
            return None
        finally:
            cursor.close()

    def delete(self, asig_id: int) -> bool:
        # Las evaluaciones se borran en cascada por la FK ON DELETE CASCADE
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM asignaturas WHERE id = ?;", (asig_id,))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite asignaturas.delete: {e}")
            return False
        finally:
            cursor.close()

    def get_alumnos_con_notas(self, asignatura_id: int) -> Optional[DetalleAsignaturaAlumnos]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT nombre FROM asignaturas WHERE id = ?;", (asignatura_id,))
            asig = cursor.fetchone()
            if not asig:
                return None

            # Consulta plana: todos los alumnos matriculados con sus posibles notas
            sql = """
                SELECT
                    al.id   AS alumno_id,
                    al.nombre || ' ' || al.apellidos AS nombre_completo,
                    ev.id   AS evaluacion_id,
                    ev.nombre AS evaluacion_nombre,
                    n.calificacion
                FROM matriculas m
                JOIN alumnos al      ON m.alumno_id     = al.id
                JOIN evaluaciones ev ON ev.asignatura_id = m.asignatura_id
                LEFT JOIN notas n    ON n.alumno_id = al.id AND n.evaluacion_id = ev.id
                WHERE m.asignatura_id = ?
                ORDER BY al.apellidos, al.id, ev.id;
            """
            cursor.execute(sql, (asignatura_id,))
            rows = cursor.fetchall()

            alumnos_map = {}
            for row in rows:
                aid = row["alumno_id"]
                if aid not in alumnos_map:
                    alumnos_map[aid] = AlumnoConNotas(
                        alumno_id=aid,
                        nombre_completo=row["nombre_completo"],
                        notas=[]
                    )
                alumnos_map[aid].notas.append(NotaDetalle(
                    evaluacion_id=row["evaluacion_id"],
                    evaluacion_nombre=row["evaluacion_nombre"],
                    calificacion=row["calificacion"]
                ))

            return DetalleAsignaturaAlumnos(
                asignatura_id=asignatura_id,
                nombre_asignatura=asig["nombre"],
                alumnos=list(alumnos_map.values())
            )
        except sqlite3.Error as e:
            print(f"Error en SQLite asignaturas.get_alumnos_con_notas: {e}")
            return None
        finally:
            cursor.close()
