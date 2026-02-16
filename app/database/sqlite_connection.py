from app.database.connection import Connection

class SQLiteConnection(Connection):
    def get_connection(self):
        # Devolver conexión SQLite
        print("devolver conexion SQLite")
        pass