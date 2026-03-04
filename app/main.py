from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from fastapi.responses import FileResponse, JSONResponse
from app.controllers.asignatura_controller import router as router_asignaturas
from app.controllers.alumnos_controller import router as router_alumnos
from app.controllers.notas_controller import router as router_notas
from app.controllers.matriculas_controller import router as router_maricula

app = FastAPI(
    title="Gestión Académica",
    description="API REST para gestionar asignaturas, alumnos y notas.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(ValidationError)
async def manejar_error_validacion(request: Request, exc: ValidationError):
    errores = exc.errors()
    mensaje = errores[0]["msg"] if errores else "Error de validación."
    return JSONResponse(status_code=422, content={"detail": mensaje})

app.include_router(router_asignaturas, prefix="/api")
app.include_router(router_alumnos, prefix="/api")
app.include_router(router_notas, prefix="/api")
app.include_router(router_maricula, prefix="/api")