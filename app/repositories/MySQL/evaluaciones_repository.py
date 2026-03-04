from app.database.mysql_connection import mysql_connection
from mysql.connector import Error
from app.models.schemas import EvaluacionCreate, EvaluacionOut
from typing import List, Optional
from app.repositories.i_evaluaciones_repository import i_evaluaciones_repository

class evaluaciones_repository(i_evaluaciones_repository):
    def __init__(self):
        self.db = mysql_connection()

    def get_by_asignatura(self, id_asignatura: int) -> List[EvaluacionOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT id, nombre, porcentaje FROM evaluaciones WHERE asignatura_id = %s ORDER BY id;"
            cursor.execute(sql, (id_asignatura,))
            return cursor.fetchall()
        except Error as e:
            print(f"Error en evaluaciones.get_by_asignatura: {e}")
            return []
        finally:
            cursor.close()

    def create(self, asignatura_id: int, datos: EvaluacionCreate) -> Optional[EvaluacionOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO evaluaciones (asignatura_id, nombre, porcentaje) VALUES (%s, %s, %s);"
            cursor.execute(sql, (asignatura_id, datos.nombre, datos.porcentaje))
            conn.commit()
            eval_id = cursor.lastrowid
            return EvaluacionOut(id=eval_id, nombre=datos.nombre, porcentaje=datos.porcentaje)
        except Error as e:
            conn.rollback()
            print(f"Error en evaluaciones.create: {e}")
            return None
        finally:
            cursor.close()

    def delete_by_asignatura(self, asignatura_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM evaluaciones WHERE asignatura_id = %s;"
            cursor.execute(sql, (asignatura_id,))
            conn.commit()
            return True
        except Error as e:
            conn.rollback()
            return False
        finally:
            cursor.close()