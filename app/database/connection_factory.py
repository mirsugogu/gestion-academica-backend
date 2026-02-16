from app.database.mysql_connection import MysqlConnection
from app.database.sqlite_connection import SQLiteConnection
from app.database.mongo_connection import MongoConnection
from app.Settings import settings
from fastapi import HTTPException

class ConnectionFactory():
    @staticmethod
    def get_connection():
        database_default = settings.DATABASE_DEFAULT

        match database_default:
            case "MYSQL":
                connection = MysqlConnection()
                return connection.get_connection()
                
            case "MONGO":
                connection = MongoConnection()
                return connection.get_connection()
            case "SQLITE": 
                connection = SQLiteConnection()
                return connection.get_connection()
            case _: 
                raise HTTPException(status_code=503, detail="La base de datos está fuera de servicio")