# Gestión Académica — Backend (FastAPI)

API REST para gestionar asignaturas, evaluaciones, alumnos y notas. Soporta **MySQL**, **SQLite** y **MongoDB** de forma transparente mediante un patrón *Repository + Factory*.

---

## Estructura del proyecto

```
app/
├── controllers/          # Routers FastAPI (un fichero por recurso)
├── database/             # Conexiones singleton: MySQL, SQLite, MongoDB
├── models/
│   └── schemas.py        # Schemas Pydantic (validación + serialización)
├── repositories/
│   ├── i_*.py            # Interfaces abstractas (contratos)
│   ├── MySQL/            # Implementación MySQL
│   ├── SQLite/           # Implementación SQLite
│   └── MongoDB/          # Implementación MongoDB
│   └── repository_factory.py  # Selecciona la implementación según .env
├── Settings.py           # Configuración desde .env (pydantic-settings)
└── main.py               # App FastAPI + CORS + exception handlers
frontend/
└── index.html            # SPA sin frameworks, PicoCSS + JS puro
```

---

## Puesta en marcha

### Requisitos previos
- Docker + Docker Compose
- Python 3.12+ (si ejecutas sin Docker)

### Con Docker Compose

```bash
# Copia y ajusta el fichero de entorno
cp .env-example .env

# Elige la base de datos (MYSQL | SQLITE | MONGO)
echo "DATABASE_DEFAULT=SQLITE" >> .env

# Levanta los servicios
docker compose up --build
```

La API quedará disponible en `http://localhost:9004`.

### Sin Docker (entorno virtual)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Crea/edita el .env
uvicorn app.main:app --reload --port 9004ç
# La estructura de datos para MySQL esta en .docker/init.sql
```

---

## Variables de entorno (`.env`)

| Variable           | Descripción                            | Ejemplo            |
|--------------------|----------------------------------------|--------------------|
| `DATABASE_DEFAULT` | Backend activo: `MYSQL`, `SQLITE`, `MONGO` | `SQLITE`       |
| `MYSQL_HOST`       | Host MySQL                             | `mysql_db`         |
| `MYSQL_PORT`       | Puerto MySQL                           | `3306`             |
| `MYSQL_DBNAME`     | Nombre de la base de datos             | `gestion_academica`|
| `MYSQL_USER`       | Usuario MySQL                          | `gestion`          |
| `MYSQL_PASSWORD`   | Contraseña MySQL                       | `secret`           |
| `SQLITE_DB_PATH`   | Ruta del fichero SQLite                | `database.db` |
| `MONGO_HOST`       | Host MongoDB                           | `mongo_db`         |
| `MONGO_PORT`       | Puerto MongoDB                         | `27017`            |
| `MONGO_DBNAME`     | Base de datos MongoDB                  | `gestion_academica`|
| `MONGO_USER`       | Usuario MongoDB (opcional)             |                    |
| `MONGO_PASSWORD`   | Contraseña MongoDB (opcional)          |                    |

---

## Endpoints principales

| Método   | Ruta                                          | Descripción                        |
|----------|-----------------------------------------------|------------------------------------|
| `GET`    | `/api/asignaturas`                            | Listar asignaturas                 |
| `POST`   | `/api/asignaturas`                            | Crear asignatura (con evaluaciones)|
| `PUT`    | `/api/asignaturas/{id}`                       | Actualizar asignatura              |
| `DELETE` | `/api/asignaturas/{id}`                       | Eliminar asignatura                |
| `GET`    | `/api/asignaturas/{id}/reporte-notas`         | Alumnos + notas de una asignatura  |
| `GET`    | `/api/alumnos`                                | Listar alumnos                     |
| `POST`   | `/api/alumnos`                                | Crear alumno                       |
| `PUT`    | `/api/alumnos/{id}`                           | Actualizar alumno                  |
| `DELETE` | `/api/alumnos/{id}`                           | Eliminar alumno                    |
| `POST`   | `/api/matriculas`                             | Matricular alumno en asignatura    |
| `GET`    | `/api/matriculas/alumno/{id}`                 | Asignaturas de un alumno           |
| `DELETE` | `/api/matriculas/alumno/{aid}/asignatura/{bid}` | Desmatricular                   |
| `POST`   | `/api/notas`                                  | Registrar nota                     |
| `PUT`    | `/api/notas/{id}`                             | Actualizar nota                    |
| `DELETE` | `/api/notas/{id}`                             | Eliminar nota                      |

Documentación interactiva disponible en `http://localhost:9004/docs` (Swagger UI).

---

## Frontend

Abre `frontend/index.html` directamente en el navegador (o sírvelo con cualquier servidor estático). En la esquina superior derecha podrás configurar la URL base de la API.

---

## Arquitectura de bases de datos

La clave del diseño es el **patrón Repository**:

1. Cada recurso define una **interfaz abstracta** (`i_alumnos_repository`, etc.) con los métodos obligatorios.  
2. Cada backend (MySQL / SQLite / MongoDB) implementa esa interfaz en su propio módulo.  
3. `repository_factory` lee `DATABASE_DEFAULT` del entorno y devuelve la instancia correcta.  
4. Los controladores solo conocen las interfaces, nunca la implementación concreta.

Cambiar de base de datos requiere únicamente modificar `DATABASE_DEFAULT` en `.env` — **sin tocar el código**.

### SQLite
- Las tablas se crean automáticamente al primer arranque (`_inicializar_esquema`).
- Se usa `PRAGMA foreign_keys = ON` para respetar las restricciones de integridad referencial.
- Conexión singleton con `check_same_thread=False` para compatibilidad con el servidor ASGI.

### MongoDB
- Enfoque referencial (no embebido): cada entidad tiene su propia colección.
- IDs numéricos autoincrementales generados con la colección `counters` (patrón *findAndModify*), para mantener compatibilidad con el contrato de las interfaces.
- Las claves foráneas se simulan consultando las colecciones relacionadas en el repositorio de asignaturas.
