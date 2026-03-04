from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.schemas import AlumnoCreate, AlumnoOut

class i_alumnos_repository(ABC):

    @abstractmethod
    def create(self, datos: AlumnoCreate) -> AlumnoOut:
        """Crea un nuevo alumno en la base de datos."""
        pass

    @abstractmethod
    def get(self, alumno_id: int) -> Optional[AlumnoOut]:
        """Obtiene un alumno por su ID."""
        pass

    @abstractmethod
    def getAll(self) -> List[AlumnoOut]:
        """Obtiene la lista de todos los alumnos."""
        pass

    @abstractmethod
    def update(self, alumno_id: int, datos: AlumnoCreate) -> Optional[AlumnoOut]:
        """Actualiza los datos de un alumno existente."""
        pass

    @abstractmethod
    def delete(self, alumno_id: int) -> bool:
        """Elimina un alumno de la base de datos."""
        pass