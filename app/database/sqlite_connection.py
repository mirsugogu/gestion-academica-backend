from app.database.connection import Connection
import sqlite3

class SQLiteConnection(Connection):
    def get_connection(self):
        # Devolver conexión SQLite
        return sqlite3.connect('gestion_academica.db')