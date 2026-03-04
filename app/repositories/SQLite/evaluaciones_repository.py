import sqlite3
from typing import List, Optional
from app.database.sqlite_connection import SQLiteConnection
from app.models.schemas import EvaluacionCreate, EvaluacionOut
from app.repositories.i_evaluaciones_repository import i_evaluaciones_repository


class evaluaciones_repository(i_evaluaciones_repository):
    """Repositorio SQLite para evaluaciones."""

    def __init__(self):
        self.db = SQLiteConnection()

    def get_by_asignatura(self, id_asignatura: int) -> List[EvaluacionOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, nombre, porcentaje FROM evaluaciones WHERE asignatura_id = ? ORDER BY id;",
                (id_asignatura,)
            )
            rows = cursor.fetchall()
            return [EvaluacionOut(id=r["id"], nombre=r["nombre"], porcentaje=r["porcentaje"]) for r in rows]
        except sqlite3.Error as e:
            print(f"Error en SQLite evaluaciones.get_by_asignatura: {e}")
            return []
        finally:
            cursor.close()

    def create(self, asignatura_id: int, datos: EvaluacionCreate) -> Optional[EvaluacionOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO evaluaciones (asignatura_id, nombre, porcentaje) VALUES (?, ?, ?);",
                (asignatura_id, datos.nombre, datos.porcentaje)
            )
            conn.commit()
            eval_id = cursor.lastrowid
            return EvaluacionOut(id=eval_id, nombre=datos.nombre, porcentaje=datos.porcentaje)
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite evaluaciones.create: {e}")
            return None
        finally:
            cursor.close()

    def delete_by_asignatura(self, asignatura_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM evaluaciones WHERE asignatura_id = ?;", (asignatura_id,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite evaluaciones.delete_by_asignatura: {e}")
            return False
        finally:
            cursor.close()
