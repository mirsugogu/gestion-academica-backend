from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models.schemas import AlumnoCreate, AlumnoOut
from app.repositories.repository_factory import repository_factory

router = APIRouter(prefix="/alumnos", tags=["Alumnos"])

factory = repository_factory()

@router.get("/{alumno_id}", response_model=AlumnoOut)
def get_alumno(alumno_id: int):
    repo = factory.get_alumnos_repository()
    res = repo.get(alumno_id)
    if not res:
        raise HTTPException(status_code=404, detail="Alumno no encontrado")
    return res

@router.get("", response_model=List[AlumnoOut])
def get_alumnos():
    repo = factory.get_alumnos_repository()
    return repo.getAll()

@router.post("", response_model=AlumnoOut, status_code=status.HTTP_201_CREATED)
def create_alumno(datos: AlumnoCreate):
    repo = factory.get_alumnos_repository()
    res = repo.create(datos)
    if not res:
        raise HTTPException(status_code=400, detail="Error al crear el alumno")
    return res

@router.put("/{alumno_id}", response_model=AlumnoOut)
def update_alumno(alumno_id: int, datos: AlumnoCreate):
    repo = factory.get_alumnos_repository()
    res = repo.update(alumno_id, datos)
    if not res:
        raise HTTPException(status_code=404, detail="Alumno no encontrado para actualizar")
    return res

@router.delete("/{alumno_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alumno(alumno_id: int):
    repo = factory.get_alumnos_repository()
    ok = repo.delete(alumno_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Alumno no encontrado")
    return None