from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models.schemas import AsignaturaCreate, AsignaturaOut, DetalleAsignaturaAlumnos
from app.repositories.repository_factory import repository_factory

router = APIRouter(prefix="/asignaturas", tags=["Asignaturas"])

factory = repository_factory()

@router.get("/{asig_id}", response_model=AsignaturaOut)
def get_asignatura(asig_id: int):
    repo = factory.get_asignaturas_repository()
    res = repo.get(asig_id)
    if not res:
        raise HTTPException(status_code=404, detail="Asignatura no encontrada")
    return res

@router.get("", response_model=List[AsignaturaOut])
def get_asignaturas():
    repo = factory.get_asignaturas_repository()
    return repo.getAll()

@router.post("", response_model=AsignaturaOut, status_code=status.HTTP_201_CREATED)
def create_asignaturas(datos: AsignaturaCreate):
    repo = factory.get_asignaturas_repository()
    res = repo.create(datos)
    if not res:
        raise HTTPException(status_code=400, detail="No se pudo crear la asignatura")
    return res

@router.put("/{asig_id}", response_model=AsignaturaOut)
def put_asignaturas(asig_id: int, datos: AsignaturaCreate):
    repo = factory.get_asignaturas_repository()
    res = repo.update(asig_id, datos)
    if not res:
        raise HTTPException(status_code=404, detail="Asignatura no encontrada para actualizar")
    return res

@router.delete("/{asig_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asignaturas(asig_id: int):
    repo = factory.get_asignaturas_repository()
    ok = repo.delete(asig_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Asignatura no encontrada.")
    return None

@router.get("/{asignatura_id}/reporte-notas", response_model=DetalleAsignaturaAlumnos)
def get_reporte_alumnos_notas(asignatura_id: int):
    """
    Obtiene la lista de alumnos matriculados y, para cada uno, 
    el detalle de sus notas en cada evaluación de la asignatura.
    """
    repo = factory.get_asignaturas_repository()
    res = repo.get_alumnos_con_notas(asignatura_id)
    if not res:
        raise HTTPException(
            status_code=404, 
            detail="Asignatura no encontrada o sin alumnos matriculados"
        )
    return res