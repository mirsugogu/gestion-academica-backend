from app.database.connection import Connection

class MongoConnection(Connection):
    def get_connection(self):
        # Devolver conexión Mongo
        print("devolver conexion Mongo")
        pass