from app.database.mysql_connection import mysql_connection
from mysql.connector import Error
from app.models.schemas import MatriculaCreate, MatriculaOut
from app.repositories.i_matriculas_repository import i_matriculas_repository
from typing import List, Optional

class matriculas_repository(i_matriculas_repository):
    def __init__(self):
        self.db = mysql_connection()

    def create(self, datos: MatriculaCreate) -> Optional[MatriculaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO matriculas (alumno_id, asignatura_id) VALUES (%s, %s);"
            cursor.execute(sql, (datos.alumno_id, datos.asignatura_id))
            conn.commit()
            return MatriculaOut(id=cursor.lastrowid, **datos.model_dump())
        except Error as e:
            conn.rollback()
            print(f"Error en matriculas.create: {e}")
            return None
        finally:
            cursor.close()

    def get_asignaturas_por_alumno(self, alumno_id: int) -> List[int]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "SELECT asignatura_id FROM matriculas WHERE alumno_id = %s;"
            cursor.execute(sql, (alumno_id,))
            # Retornamos solo la lista de IDs de las asignaturas
            return [row[0] for row in cursor.fetchall()]
        finally:
            cursor.close()

    def delete(self, alumno_id: int, asignatura_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM matriculas WHERE alumno_id = %s AND asignatura_id = %s;"
            cursor.execute(sql, (alumno_id, asignatura_id))
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            conn.rollback()
            return False
        finally:
            cursor.close()