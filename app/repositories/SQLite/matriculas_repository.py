import sqlite3
from typing import List, Optional
from app.database.sqlite_connection import SQLiteConnection
from app.models.schemas import MatriculaCreate, MatriculaOut
from app.repositories.i_matriculas_repository import i_matriculas_repository


class matriculas_repository(i_matriculas_repository):
    """Repositorio SQLite para matrículas."""

    def __init__(self):
        self.db = SQLiteConnection()

    def create(self, datos: MatriculaCreate) -> Optional[MatriculaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO matriculas (alumno_id, asignatura_id) VALUES (?, ?);",
                (datos.alumno_id, datos.asignatura_id)
            )
            conn.commit()
            return MatriculaOut(
                id=cursor.lastrowid,
                alumno_id=datos.alumno_id,
                asignatura_id=datos.asignatura_id
            )
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite matriculas.create: {e}")
            return None
        finally:
            cursor.close()

    def get_asignaturas_por_alumno(self, alumno_id: int) -> List[int]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT asignatura_id FROM matriculas WHERE alumno_id = ?;",
                (alumno_id,)
            )
            return [row["asignatura_id"] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Error en SQLite matriculas.get_asignaturas_por_alumno: {e}")
            return []
        finally:
            cursor.close()

    def delete(self, alumno_id: int, asignatura_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM matriculas WHERE alumno_id = ? AND asignatura_id = ?;",
                (alumno_id, asignatura_id)
            )
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite matriculas.delete: {e}")
            return False
        finally:
            cursor.close()
