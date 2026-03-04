from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.schemas import MatriculaCreate, MatriculaOut

class i_matriculas_repository(ABC):
    @abstractmethod
    def create(self, datos: MatriculaCreate) -> Optional[MatriculaOut]:
        pass

    @abstractmethod
    def get_asignaturas_por_alumno(self, alumno_id: int) -> List[int]:
        pass

    @abstractmethod
    def delete(self, alumno_id: int, asignatura_id: int) -> bool:
        pass