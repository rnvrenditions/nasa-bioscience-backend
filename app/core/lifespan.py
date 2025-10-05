from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.mongo_db import connect_to_mongo, close_mongo_connection
from app.db.neo4j_db import connect_to_neo4j, close_neo4j_connection
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    await connect_to_neo4j()
    print("Databases connected successfully!")
    yield
    await close_mongo_connection()
    await close_neo4j_connection()
    print("Databases disconnected.")