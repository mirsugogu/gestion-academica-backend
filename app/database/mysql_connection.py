from app.database.connection import Connection
import mysql.connector
from mysql.connector import Error
from app.Settings import settings

class MysqlConnection(Connection):
    def get_connection(self):
        try:
            # Configuración de la conexión
            conexion = mysql.connector.connect(
                host= settings.MYSQL_HOST,
                user= settings.MYSQL_USER,
                password= settings.MYSQL_PASSWORD,
                database= settings.MYSQL_DBNAME
            )
            return conexion

        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
        