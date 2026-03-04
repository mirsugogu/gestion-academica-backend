from app.database.connection import Connection
from app.Settings import settings
from pymongo import MongoClient
from pymongo.database import Database


class MongoConnection(Connection):
    """
    Conexión singleton a MongoDB usando pymongo.
    Devuelve la instancia de la base de datos (pymongo.database.Database)
    para que los repositorios puedan acceder a sus colecciones.
    """
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoConnection, cls).__new__(cls)
        return cls._instance

    def get_connection(self) -> Database:
        try:
            if self._client is None:
                self._client = MongoClient(
                    host=settings.MONGO_HOST,
                    port=settings.MONGO_PORT,
                    username=settings.MONGO_USER if settings.MONGO_USER else None,
                    password=settings.MONGO_PASSWORD if settings.MONGO_PASSWORD else None,
                    serverSelectionTimeoutMS=5000,
                )
                self._db = self._client[settings.MONGO_DBNAME]
                print(f">>> Conexión única a MongoDB establecida en {settings.MONGO_HOST}:{settings.MONGO_PORT}")
            return self._db
        except Exception as e:
            print(f"Error al conectar a MongoDB: {e}")
            return None