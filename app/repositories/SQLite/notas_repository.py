import sqlite3
from typing import List, Optional
from app.database.sqlite_connection import SQLiteConnection
from app.models.schemas import NotaCreate, NotaUpdate, NotaOut
from app.repositories.i_notas_repository import i_notas_repository


class notas_repository(i_notas_repository):
    """Repositorio SQLite para notas."""

    def __init__(self):
        self.db = SQLiteConnection()

    def create(self, datos: NotaCreate) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO notas (alumno_id, evaluacion_id, calificacion) VALUES (?, ?, ?);",
                (datos.alumno_id, datos.evaluacion_id, datos.calificacion)
            )
            conn.commit()
            nota_id = cursor.lastrowid
            return NotaOut(
                id=nota_id,
                alumno_id=datos.alumno_id,
                evaluacion_id=datos.evaluacion_id,
                calificacion=datos.calificacion
            )
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite notas.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, nota_id: int) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, alumno_id, evaluacion_id, calificacion FROM notas WHERE id = ?;",
                (nota_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None
            return NotaOut(
                id=row["id"],
                alumno_id=row["alumno_id"],
                evaluacion_id=row["evaluacion_id"],
                calificacion=row["calificacion"]
            )
        except sqlite3.Error as e:
            print(f"Error en SQLite notas.get: {e}")
            return None
        finally:
            cursor.close()

    def get_by_alumno(self, alumno_id: int) -> List[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, alumno_id, evaluacion_id, calificacion FROM notas WHERE alumno_id = ?;",
                (alumno_id,)
            )
            rows = cursor.fetchall()
            return [
                NotaOut(
                    id=r["id"],
                    alumno_id=r["alumno_id"],
                    evaluacion_id=r["evaluacion_id"],
                    calificacion=r["calificacion"]
                ) for r in rows
            ]
        except sqlite3.Error as e:
            print(f"Error en SQLite notas.get_by_alumno: {e}")
            return []
        finally:
            cursor.close()

    def update(self, nota_id: int, datos: NotaUpdate) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE notas SET calificacion = ? WHERE id = ?;",
                (datos.calificacion, nota_id)
            )
            conn.commit()
            if cursor.rowcount > 0:
                return self.get(nota_id)
            return None
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite notas.update: {e}")
            return None
        finally:
            cursor.close()

    def delete(self, nota_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM notas WHERE id = ?;", (nota_id,))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite notas.delete: {e}")
            return False
        finally:
            cursor.close()
