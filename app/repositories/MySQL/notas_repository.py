from app.database.mysql_connection import mysql_connection
from mysql.connector import Error
from app.models.schemas import NotaCreate, NotaUpdate, NotaOut
from app.repositories.i_notas_repository import i_notas_repository
from typing import List, Optional

class notas_repository(i_notas_repository):
    def __init__(self):
        self.db = mysql_connection()

    def create(self, datos: NotaCreate) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = """INSERT INTO notas (alumno_id, evaluacion_id, calificacion) 
                     VALUES (%s, %s, %s);"""
            cursor.execute(sql, (datos.alumno_id, datos.evaluacion_id, datos.calificacion))
            conn.commit()
            
            nota_id = cursor.lastrowid
            return NotaOut(
                id=nota_id, 
                alumno_id=datos.alumno_id, 
                evaluacion_id=datos.evaluacion_id, 
                calificacion=datos.calificacion
            )
        except Error as e:
            conn.rollback()
            print(f"Error en notas_repository.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, nota_id: int) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT id, alumno_id, evaluacion_id, calificacion FROM notas WHERE id = %s;"
            cursor.execute(sql, (nota_id,))
            res = cursor.fetchone()
            return NotaOut(**res) if res else None
        except Error as e:
            print(f"Error en notas_repository.get: {e}")
            return None
        finally:
            cursor.close()

    def get_by_alumno(self, alumno_id: int) -> List[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT id, alumno_id, evaluacion_id, calificacion FROM notas WHERE alumno_id = %s;"
            cursor.execute(sql, (alumno_id,))
            res = cursor.fetchall()
            return [NotaOut(**row) for row in res]
        except Error as e:
            print(f"Error en notas_repository.get_by_alumno: {e}")
            return []
        finally:
            cursor.close()

    def update(self, nota_id: int, datos: NotaUpdate) -> Optional[NotaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            # Actualizamos la calificación de una nota específica por su ID
            sql = "UPDATE notas SET calificacion = %s WHERE id = %s;"
            cursor.execute(sql, (datos.calificacion, nota_id))
            conn.commit()
            
            if cursor.rowcount > 0:
                # Recuperamos el registro completo para devolver el objeto NotaOut
                return self.get(nota_id)
            return None
        except Error as e:
            conn.rollback()
            print(f"Error en notas_repository.update: {e}")
            return None
        finally:
            cursor.close()

    def delete(self, nota_id: int) -> bool:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            sql = "DELETE FROM notas WHERE id = %s;"
            cursor.execute(sql, (nota_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            conn.rollback()
            print(f"Error en notas_repository.delete: {e}")
            return False
        finally:
            cursor.close()