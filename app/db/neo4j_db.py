import os
from neo4j import AsyncGraphDatabase

driver: AsyncGraphDatabase = None

async def connect_to_neo4j():
    global driver
    try:
        uri = os.getenv("NEO4J_URI")
        user = os.getenv("NEO4J_USER")
        password = os.getenv("NEO4J_PASSWORD")
        driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
        await driver.verify_connectivity()
        print(f"Connected to Neo4j successfully")
    except Exception as e:
        print(f"Failed to connect to Neo4j: {e}")
async def close_neo4j_connection():
    if driver:
        await driver.close()
def get_neo4j_driver():
    return driver