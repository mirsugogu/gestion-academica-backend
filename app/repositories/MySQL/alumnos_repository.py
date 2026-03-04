from app.database.mysql_connection import mysql_connection
from mysql.connector import Error
from app.models.schemas import AlumnoCreate, AlumnoOut
from app.repositories.i_alumnos_repository import i_alumnos_repository
from typing import List, Optional

class alumnos_repository(i_alumnos_repository):
    def __init__(self):
        self.db = mysql_connection()

    def create(self, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO alumnos (nombre, apellidos) VALUES (%s, %s);"
            cursor.execute(sql, (datos.nombre, datos.apellidos))
            conn.commit()
            alumno_id = cursor.lastrowid
            return AlumnoOut(id=alumno_id, nombre=datos.nombre, apellidos=datos.apellidos)
        except Error as e:
            conn.rollback()
            print(f"Error en alumnos_repository.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, alumno_id: int) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT id, nombre, apellidos FROM alumnos WHERE id = %s;"
            cursor.execute(sql, (alumno_id,))
            res = cursor.fetchone()
            return AlumnoOut(**res) if res else None
        except Error as e:
            print(f"Error en alumnos_repository.get: {e}")
            return None
        finally:
            cursor.close()

    def getAll(self) -> List[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT id, nombre, apellidos FROM alumnos ORDER BY apellidos, nombre;"
            cursor.execute(sql)
            res = cursor.fetchall()
            return [AlumnoOut(**row) for row in res]
        except Error as e:
            print(f"Error en alumnos_repository.getAll: {e}")
            return []
        finally:
            cursor.close()

    def update(self, alumno_id: int, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "UPDATE alumnos SET nombre = %s, apellidos = %s WHERE id = %s;"
            cursor.execute(sql, (datos.nombre, datos.apellidos, alumno_id))
            conn.commit()
            if cursor.rowcount > 0:
                return AlumnoOut(id=alumno_id, **datos.model_dump())
            return None
        except Error as e:
            conn.rollback()
            print(f"Error en alumnos_repository.update: {e}")
            return None
        finally:
            cursor.close()

    def delete(self, alumno_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM alumnos WHERE id = %s;"
            cursor.execute(sql, (alumno_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            conn.rollback()
            print(f"Error en alumnos_repository.delete: {e}")
            return False
        finally:
            cursor.close()