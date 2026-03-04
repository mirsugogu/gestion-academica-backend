from app.database.connection import Connection
from app.Settings import settings
import sqlite3
import os


class SQLiteConnection(Connection):
    """
    Conexión singleton a SQLite.
    Usa row_factory=sqlite3.Row para poder acceder a las columnas por nombre,
    igual que el cursor dictionary=True de MySQL.
    """
    _instance = None
    _conn = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SQLiteConnection, cls).__new__(cls)
        return cls._instance

    def get_connection(self) -> sqlite3.Connection:
        try:
            if self._conn is None:
                db_path = settings.SQLITE_DB_PATH
                # Aseguramos que existe el directorio padre si hace falta
                parent = os.path.dirname(db_path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                self._conn = sqlite3.connect(db_path, check_same_thread=False)
                self._conn.row_factory = sqlite3.Row
                # Activamos las claves foráneas (desactivadas por defecto en SQLite)
                self._conn.execute("PRAGMA foreign_keys = ON;")
                self._inicializar_esquema()
                print(f">>> Conexión única a SQLite establecida en {db_path}")
            return self._conn
        except sqlite3.Error as e:
            print(f"Error al conectar a SQLite: {e}")
            return None

    def _inicializar_esquema(self):
        """Crea las tablas si no existen (equivalente al init.sql de MySQL)."""
        cursor = self._conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS asignaturas (
                id     INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS evaluaciones (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                asignatura_id INTEGER NOT NULL,
                nombre        TEXT    NOT NULL,
                porcentaje    REAL    NOT NULL,
                FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS alumnos (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre    TEXT NOT NULL,
                apellidos TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS matriculas (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                alumno_id     INTEGER NOT NULL,
                asignatura_id INTEGER NOT NULL,
                FOREIGN KEY (alumno_id)     REFERENCES alumnos(id)     ON DELETE CASCADE,
                FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS notas (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                alumno_id     INTEGER NOT NULL,
                evaluacion_id INTEGER NOT NULL,
                calificacion  REAL    DEFAULT 0.0,
                UNIQUE(alumno_id, evaluacion_id),
                FOREIGN KEY (alumno_id)     REFERENCES alumnos(id)      ON DELETE CASCADE,
                FOREIGN KEY (evaluacion_id) REFERENCES evaluaciones(id) ON DELETE CASCADE
            );
        """)
        self._conn.commit()
        cursor.close()