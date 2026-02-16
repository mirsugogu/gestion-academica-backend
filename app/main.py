from fastapi import FastAPI
from app.database.connection_factory import ConnectionFactory



app = FastAPI()


@app.get("/")
def read_root():
   factory= ConnectionFactory()
   connection = factory.get_connection()


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}