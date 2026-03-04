from pydantic import BaseModel, field_validator
from typing import List, Optional

# --- Evaluaciones ---

class EvaluacionCreate(BaseModel):
    nombre: str
    porcentaje: float

class EvaluacionOut(BaseModel):
    id: int
    nombre: str
    porcentaje: float

# --- Asignaturas ---

class AsignaturaCreate(BaseModel):
    nombre: str
    evaluaciones: List[EvaluacionCreate]

    # Validamos que los porcentajes sumen exactamente 100
    @field_validator("evaluaciones")
    @classmethod
    def comprobar_porcentajes(cls, lista):
        if len(lista) == 0:
            raise ValueError("Tienes que añadir al menos una evaluación.")
        total = sum(e.porcentaje for e in lista)
        if abs(total - 100.0) > 0.01:
            raise ValueError(f"Los porcentajes deben sumar 100%. Ahora suman {total:.2f}%.")
        return lista

class AsignaturaOut(BaseModel):
    id: int
    nombre: str
    evaluaciones: List[EvaluacionOut] = []


class NotaDetalle(BaseModel):
    evaluacion_id: int
    evaluacion_nombre: str
    calificacion: Optional[float] = None

class AlumnoConNotas(BaseModel):
    alumno_id: int
    nombre_completo: str
    notas: List[NotaDetalle]

class DetalleAsignaturaAlumnos(BaseModel):
    asignatura_id: int
    nombre_asignatura: str
    alumnos: List[AlumnoConNotas]

# --- Alumnos ---

class AlumnoCreate(BaseModel):
    nombre: str
    apellidos: str

class AlumnoOut(BaseModel):
    id: int
    nombre: str
    apellidos: str


# --- Notas ---

class NotaBase(BaseModel):
    """Propiedades comunes para la validación de datos."""
    calificacion: float

    @field_validator("calificacion")
    @classmethod
    def comprobar_nota(cls, v: float):
        if v < 0 or v > 10:
            raise ValueError("La calificación debe estar entre 0 y 10.")
        return v

class NotaCreate(NotaBase):
    """Datos necesarios para crear una nueva nota."""
    alumno_id: int
    evaluacion_id: int

class NotaUpdate(NotaBase):
    """
    Datos permitidos para actualizar. 
    Normalmente solo permitimos editar la calificación.
    """
    pass

class NotaOut(NotaBase):
    """Esquema de respuesta que incluye el ID generado por la base de datos."""
    id: int
    alumno_id: int
    evaluacion_id: int

# --- Matrículas ---

class MatriculaBase(BaseModel):
    alumno_id: int
    asignatura_id: int

class MatriculaCreate(MatriculaBase):
    pass

class MatriculaOut(MatriculaBase):
    id: int
    alumno_id: int
    asignatura_id: int

# Schema útil para ver qué asignaturas tiene un alumno
class AlumnoMatriculas(BaseModel):
    alumno_id: int
    asignaturas_ids: List[int]