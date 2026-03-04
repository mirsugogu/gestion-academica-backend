import sqlite3
from typing import List, Optional
from app.database.sqlite_connection import SQLiteConnection
from app.models.schemas import AlumnoCreate, AlumnoOut
from app.repositories.i_alumnos_repository import i_alumnos_repository


class alumnos_repository(i_alumnos_repository):
    """Repositorio SQLite para alumnos."""

    def __init__(self):
        self.db = SQLiteConnection()

    def create(self, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO alumnos (nombre, apellidos) VALUES (?, ?);",
                (datos.nombre, datos.apellidos)
            )
            conn.commit()
            alumno_id = cursor.lastrowid
            return AlumnoOut(id=alumno_id, nombre=datos.nombre, apellidos=datos.apellidos)
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite alumnos.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, alumno_id: int) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, nombre, apellidos FROM alumnos WHERE id = ?;",
                (alumno_id,)
            )
            row = cursor.fetchone()
            return AlumnoOut(id=row["id"], nombre=row["nombre"], apellidos=row["apellidos"]) if row else None
        except sqlite3.Error as e:
            print(f"Error en SQLite alumnos.get: {e}")
            return None
        finally:
            cursor.close()

    def getAll(self) -> List[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, nombre, apellidos FROM alumnos ORDER BY apellidos, nombre;")
            rows = cursor.fetchall()
            return [AlumnoOut(id=r["id"], nombre=r["nombre"], apellidos=r["apellidos"]) for r in rows]
        except sqlite3.Error as e:
            print(f"Error en SQLite alumnos.getAll: {e}")
            return []
        finally:
            cursor.close()

    def update(self, alumno_id: int, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE alumnos SET nombre = ?, apellidos = ? WHERE id = ?;",
                (datos.nombre, datos.apellidos, alumno_id)
            )
            conn.commit()
            if cursor.rowcount > 0:
                return AlumnoOut(id=alumno_id, nombre=datos.nombre, apellidos=datos.apellidos)
            return None
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite alumnos.update: {e}")
            return None
        finally:
            cursor.close()

    def delete(self, alumno_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM alumnos WHERE id = ?;", (alumno_id,))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error en SQLite alumnos.delete: {e}")
            return False
        finally:
            cursor.close()
