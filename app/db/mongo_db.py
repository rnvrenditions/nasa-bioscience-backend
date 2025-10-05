import os
from motor.motor_asyncio import AsyncIOMotorClient

client: AsyncIOMotorClient = None
db = None

async def connect_to_mongo():
    global client, db
    try:
        uri = os.getenv("MONGO_URI")
        db_name = os.getenv("MONGO_DB_NAME")
        client = AsyncIOMotorClient(uri)
        db = client[db_name]
        await client.admin.command('ping')
        print("Connected to MongoDB successfully.")
    except Exception as e:
        print("Failed to connect to MongoDB: {e}")
async def close_mongo_connection():
    if client:
        client.close()
def get_mongo_db():
    return db