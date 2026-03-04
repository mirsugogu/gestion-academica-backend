from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.schemas import NotaCreate, NotaUpdate, NotaOut

class i_notas_repository(ABC):
    
    @abstractmethod
    def create(self, datos: NotaCreate) -> Optional[NotaOut]:
        """Crea un nuevo registro de nota en la base de datos."""
        pass

    @abstractmethod
    def get(self, nota_id: int) -> Optional[NotaOut]:
        """Obtiene una nota específica por su ID único."""
        pass

    @abstractmethod
    def get_by_alumno(self, alumno_id: int) -> List[NotaOut]:
        """Recupera todas las notas asociadas a un alumno concreto."""
        pass

    @abstractmethod
    def update(self, nota_id: int, datos: NotaUpdate) -> Optional[NotaOut]:
        """Actualiza la calificación de una nota existente."""
        pass

    @abstractmethod
    def delete(self, nota_id: int) -> bool:
        """Elimina el registro de una nota por su ID."""
        pass