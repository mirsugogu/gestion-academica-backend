from app.database.connection import Connection
import mysql.connector
from mysql.connector import Error
from app.Settings import settings

class mysql_connection(Connection):
    _instance = None  # Almacena la instancia única de la clase
    _conn = None      # Almacena la conexión física a la base de datos

    def __new__(cls):
        # Si no existe la instancia de la clase, la crea
        if cls._instance is None:
            cls._instance = super(mysql_connection, cls).__new__(cls)
        return cls._instance

    def get_connection(self):
        try:
            # Si la conexión no existe o se ha perdido, la crea/reconecta
            if self._conn is None or not self._conn.is_connected():
                self._conn = mysql.connector.connect(
                    host=settings.MYSQL_HOST,
                    user=settings.MYSQL_USER,
                    password=settings.MYSQL_PASSWORD,
                    database=settings.MYSQL_DBNAME
                )
                print(">>> Conexión única a MySQL establecida")
            return self._conn
        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
            return None