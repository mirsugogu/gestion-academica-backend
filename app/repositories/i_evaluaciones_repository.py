from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.schemas import EvaluacionCreate, EvaluacionOut

class i_evaluaciones_repository(ABC):

    @abstractmethod
    def get_by_asignatura(self, id_asignatura: int) -> List[dict]:
        """Obtiene todas las evaluaciones asociadas a una asignatura."""
        pass

    @abstractmethod
    def create(self, asignatura_id: int, datos: EvaluacionCreate) -> Optional[EvaluacionOut]:
        """Crea una nueva evaluación para una asignatura específica."""
        pass

    @abstractmethod
    def delete_by_asignatura(self, asignatura_id: int) -> bool:
        """Elimina todas las evaluaciones de una asignatura."""
        pass