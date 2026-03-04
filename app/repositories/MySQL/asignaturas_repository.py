from app.database.mysql_connection import mysql_connection
from app.repositories.MySQL.evaluaciones_repository import evaluaciones_repository
from mysql.connector import Error
from app.models.schemas import AsignaturaCreate, AsignaturaOut, DetalleAsignaturaAlumnos, AlumnoConNotas, NotaDetalle
from app.repositories.i_asignaturas_repository import i_asignaturas_repository
from typing import List, Optional

class asignaturas_repository(i_asignaturas_repository):
    def __init__(self):
        self.db = mysql_connection()
        self.eval_repo = evaluaciones_repository()

    def create(self, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO asignaturas (nombre) VALUES (%s);", (datos.nombre,))
            conn.commit()
            asignatura_id = cursor.lastrowid
            
            evaluaciones_creadas = []
            for eval_item in datos.evaluaciones:
                nueva = self.eval_repo.create(asignatura_id, eval_item)
                if nueva:
                    evaluaciones_creadas.append(nueva)
            
            return AsignaturaOut(id=asignatura_id, nombre=datos.nombre, evaluaciones=evaluaciones_creadas)
        except Error as e:
            conn.rollback()
            print(f"Error en asignaturas.create: {e}")
            return None
        finally:
            cursor.close()

    def get(self, asig_id: int) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, nombre FROM asignaturas WHERE id = %s;", (asig_id,))
            asignatura = cursor.fetchone()
            if not asignatura:
                return None
            
            evals = self.eval_repo.get_by_asignatura(asig_id)
            return AsignaturaOut(id=asignatura['id'], nombre=asignatura['nombre'], evaluaciones=evals)
        finally:
            cursor.close()

    def getAll(self) -> List[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, nombre FROM asignaturas ORDER BY id;")
            asignaturas_db = cursor.fetchall()
            
            resultado = []
            for asig in asignaturas_db:
                evals = self.eval_repo.get_by_asignatura(asig['id'])
                resultado.append(AsignaturaOut(id=asig['id'], nombre=asig['nombre'], evaluaciones=evals))
            return resultado
        finally:
            cursor.close()

    def update(self, asig_id: int, datos: AsignaturaCreate) -> Optional[AsignaturaOut]:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE asignaturas SET nombre = %s WHERE id = %s;", (datos.nombre, asig_id))
            conn.commit()
            
            self.eval_repo.delete_by_asignatura(asig_id)
            for eval_item in datos.evaluaciones:
                self.eval_repo.create(asig_id, eval_item)
            
            return self.get(asig_id)
        except Error as e:
            conn.rollback()
            return None
        finally:
            cursor.close()

    def delete(self, asig_id: int) -> bool:
        self.eval_repo.delete_by_asignatura(asig_id)
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM asignaturas WHERE id = %s;", (asig_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()

    def get_alumnos_con_notas(self, asignatura_id: int) -> Optional[DetalleAsignaturaAlumnos]:
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT nombre FROM asignaturas WHERE id = %s", (asignatura_id,))
            asig = cursor.fetchone()
            if not asig:
                return None

            # 2. Consulta plana de todos los alumnos matriculados y sus posibles notas
            sql = """
                SELECT 
                    al.id as alumno_id, 
                    CONCAT(al.nombre, ' ', al.apellidos) as nombre_completo,
                    ev.id as evaluacion_id,
                    ev.nombre as evaluacion_nombre,
                    n.calificacion
                FROM matriculas m
                JOIN alumnos al ON m.alumno_id = al.id
                JOIN evaluaciones ev ON ev.asignatura_id = m.asignatura_id
                LEFT JOIN notas n ON n.alumno_id = al.id AND n.evaluacion_id = ev.id
                WHERE m.asignatura_id = %s
                ORDER BY al.apellidos, al.id, ev.id;
            """
            cursor.execute(sql, (asignatura_id,))
            rows = cursor.fetchall()

            alumnos_map = {}
            for row in rows:
                print(f"DEBUG: Datos de la fila -> {row}")
                aid = row['alumno_id']
                if aid not in alumnos_map:
                    alumnos_map[aid] = AlumnoConNotas(
                        alumno_id=aid,
                        nombre_completo=row['nombre_completo'],
                        notas=[]
                    )
                
                alumnos_map[aid].notas.append(NotaDetalle(
                    evaluacion_id=row['evaluacion_id'],
                    evaluacion_nombre=row['evaluacion_nombre'],
                    calificacion=row['calificacion']
                ))

            return DetalleAsignaturaAlumnos(
                asignatura_id=asignatura_id,
                nombre_asignatura=asig['nombre'],
                alumnos=list(alumnos_map.values())
            )
        finally:
            cursor.close()