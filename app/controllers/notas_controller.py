from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models.schemas import NotaCreate, NotaUpdate, NotaOut
from app.repositories.repository_factory import repository_factory

router = APIRouter(prefix="/notas", tags=["Notas"])

factory = repository_factory()

@router.get("/alumno/{alumno_id}", response_model=List[NotaOut])
def get_notas_por_alumno(alumno_id: int):
    """Obtiene todas las calificaciones de un alumno específico."""
    repo = factory.get_notas_repository()
    return repo.get_by_alumno(alumno_id)

@router.post("", response_model=NotaOut, status_code=status.HTTP_201_CREATED)
def create_nota(datos: NotaCreate):
    """Registra una nueva calificación."""
    repo = factory.get_notas_repository()
    res = repo.create(datos)
    if not res:
        # 400 porque probablemente el alumno_id o evaluacion_id no existan (FK Error)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Error al registrar la nota. Verifique que el alumno y la evaluación existan."
        )
    return res

@router.put("/{nota_id}", response_model=NotaOut)
def update_nota(nota_id: int, datos: NotaUpdate):
    """Actualiza la calificación de una nota existente por su ID."""
    repo = factory.get_notas_repository()
    res = repo.update(nota_id, datos)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nota no encontrada para actualizar"
        )
    return res

@router.delete("/{nota_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_nota(nota_id: int):
    """Elimina un registro de nota."""
    repo = factory.get_notas_repository()
    ok = repo.delete(nota_id)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nota no encontrada"
        )
    return None