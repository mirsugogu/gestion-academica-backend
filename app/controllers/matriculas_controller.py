from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models.schemas import MatriculaCreate, MatriculaOut
from app.repositories.repository_factory import repository_factory

router = APIRouter(prefix="/matriculas", tags=["Matrículas"], redirect_slashes=False)
factory = repository_factory()

@router.post("", response_model=MatriculaOut, status_code=status.HTTP_201_CREATED)
def matricular_alumno(datos: MatriculaCreate):
    repo = factory.get_matriculas_repository()
    res = repo.create(datos)
    if not res:
        raise HTTPException(
            status_code=400, 
            detail="No se pudo realizar la matrícula. Verifique si el alumno ya está matriculado o si los IDs son correctos."
        )
    return res

@router.get("/alumno/{alumno_id}", response_model=List[int])
def get_asignaturas_alumno(alumno_id: int):
    repo = factory.get_matriculas_repository()
    return repo.get_asignaturas_por_alumno(alumno_id)

@router.delete("/alumno/{alumno_id}/asignatura/{asignatura_id}", status_code=status.HTTP_204_NO_CONTENT)
def desmatricular_alumno(alumno_id: int, asignatura_id: int):
    repo = factory.get_matriculas_repository()
    ok = repo.delete(alumno_id, asignatura_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Matrícula no encontrada.")
    return None