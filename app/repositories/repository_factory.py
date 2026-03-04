from app.Settings import settings

# --- Interfaces ---
from app.repositories.i_asignaturas_repository import i_asignaturas_repository
from app.repositories.i_alumnos_repository import i_alumnos_repository
from app.repositories.i_notas_repository import i_notas_repository
from app.repositories.i_matriculas_repository import i_matriculas_repository

# --- MySQL ---
from app.repositories.MySQL.asignaturas_repository import asignaturas_repository as mysql_asignaturas
from app.repositories.MySQL.alumnos_repository import alumnos_repository as mysql_alumnos
from app.repositories.MySQL.notas_repository import notas_repository as mysql_notas
from app.repositories.MySQL.matriculas_repository import matriculas_repository as mysql_matriculas

# --- SQLite ---
from app.repositories.SQLite.asignaturas_repository import asignaturas_repository as sqlite_asignaturas
from app.repositories.SQLite.alumnos_repository import alumnos_repository as sqlite_alumnos
from app.repositories.SQLite.notas_repository import notas_repository as sqlite_notas
from app.repositories.SQLite.matriculas_repository import matriculas_repository as sqlite_matriculas

# --- MongoDB ---
from app.repositories.MongoDB.asignaturas_repository import asignaturas_repository as mongo_asignaturas
from app.repositories.MongoDB.alumnos_repository import alumnos_repository as mongo_alumnos
from app.repositories.MongoDB.notas_repository import notas_repository as mongo_notas
from app.repositories.MongoDB.matriculas_repository import matriculas_repository as mongo_matriculas


class repository_factory:
    """
    Fábrica de repositorios.
    Lee la variable DATABASE_DEFAULT del fichero .env para decidir
    qué implementación concreta devolver.
    Valores válidos: MYSQL | SQLITE | MONGO
    """

    @staticmethod
    def get_asignaturas_repository() -> i_asignaturas_repository:
        match settings.DATABASE_DEFAULT.upper():
            case "MYSQL":
                return mysql_asignaturas()
            case "MONGO":
                return mongo_asignaturas()
            case "SQLITE":
                return sqlite_asignaturas()
            case _:
                raise ValueError(f"Base de datos no soportada: {settings.DATABASE_DEFAULT}")

    @staticmethod
    def get_alumnos_repository() -> i_alumnos_repository:
        match settings.DATABASE_DEFAULT.upper():
            case "MYSQL":
                return mysql_alumnos()
            case "MONGO":
                return mongo_alumnos()
            case "SQLITE":
                return sqlite_alumnos()
            case _:
                raise ValueError(f"Base de datos no soportada: {settings.DATABASE_DEFAULT}")

    @staticmethod
    def get_notas_repository() -> i_notas_repository:
        match settings.DATABASE_DEFAULT.upper():
            case "MYSQL":
                return mysql_notas()
            case "MONGO":
                return mongo_notas()
            case "SQLITE":
                return sqlite_notas()
            case _:
                raise ValueError(f"Base de datos no soportada: {settings.DATABASE_DEFAULT}")

    @staticmethod
    def get_matriculas_repository() -> i_matriculas_repository:
        match settings.DATABASE_DEFAULT.upper():
            case "MYSQL":
                return mysql_matriculas()
            case "MONGO":
                return mongo_matriculas()
            case "SQLITE":
                return sqlite_matriculas()
            case _:
                raise ValueError(f"Base de datos no soportada: {settings.DATABASE_DEFAULT}")
