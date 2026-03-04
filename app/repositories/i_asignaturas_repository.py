from abc import ABC, abstractmethod
from app.models.schemas import AsignaturaCreate, AsignaturaOut, DetalleAsignaturaAlumnos
from typing import List, Optional


class i_asignaturas_repository(ABC):
    @abstractmethod
    def create(self, datos: AsignaturaCreate) -> AsignaturaOut:
        pass
    @abstractmethod
    def get(self, asig_id: int) -> AsignaturaOut:
        pass
    @abstractmethod
    def getAll(self) -> List[AsignaturaOut]:
        pass
    @abstractmethod
    def update(self, asig_id: int, datos: AsignaturaCreate) -> AsignaturaOut:
        pass
    @abstractmethod
    def delete(self, asig_id: int) -> bool:
        pass
    @abstractmethod
    def get_alumnos_con_notas(self, asig_id: int)-> Optional[DetalleAsignaturaAlumnos]:
        pass