import asyncio
import json
from neo4j import AsyncGraphDatabase
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from app.services.knowledge_graph import extract_entities_and_relations
from app.services.summarizer import summarize_publication

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

async def ingest_publication_to_neo4j(tx, pub_data: dict, pub_id: str):
    """
    Neo4j transaction function to create graph elements.
    Called by the ingestion process for each publication.
    """
    extraction = await extract_entities_and_relations(pub_data['full_text']) 

    await tx.run("""
        MERGE (p:Publication {mongo_id: $id})
        ON CREATE SET p.title = $title, p.abstract = $abstract
        """,
        id=pub_id, title=pub_data['title'], abstract=pub_data['abstract']
    )

    for author_name in pub_data.get('authors', []):
        await tx.run("""
            MERGE (a:Author {name: $author_name})
            MERGE (a)-[:HAS_AUTHOR]->(p:Publication {mongo_id: $id})
            """,
            author_name=author_name, id=pub_id
        )

    for rel in extraction['relations']:
        subject = rel.get('subject')
        relation = rel.get('relation').upper().replace(' ', '_') 
        obj = rel.get('object')

        if subject and obj and relation:
            await tx.run("""
                MERGE (e1:Entity {name: $subject})
                MERGE (e2:Entity {name: $object})
                MERGE (e1)-[r:STUDIED_RELATION {type: $relation_type}]->(e2)
                MERGE (p:Publication {mongo_id: $id})-[:DESCRIBES_FINDING]->(e1)
                MERGE (p)-[:DESCRIBES_FINDING]->(e2)
                """,
                subject=subject, object=obj, relation_type=relation, id=pub_id
            )

async def main_ingest_process():
    mongo_client = None
    neo4j_driver = None
    
    try:
        with open('nasa_publications.json', 'r', encoding='utf-8') as f:
            publications = json.load(f)
        mongo_client = AsyncIOMotorClient(MONGO_URI)
        mongo_db = mongo_client[MONGO_DB_NAME] 
        
        neo4j_driver = AsyncGraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        await neo4j_driver.verify_connectivity()
        
        print(f"Starting ingestion of {len(publications)} publications...")

        for i, pub in enumerate(publications):
            pub_id = str(i + 1)
            
            summary_text = await summarize_publication(pub['full_text'])
            
            mongo_document = {
                "title": pub['title'],
                "authors": pub['authors'],
                "abstract": pub['abstract'],
                "full_text": pub['full_text'],
                "summary": summary_text, 
                "neo4j_id": pub_id 
            }
            
            await mongo_db["publications"].insert_one(mongo_document)
            
            async with neo4j_driver.session() as session:
                await session.execute_write(ingest_publication_to_neo4j, mongo_document, pub_id)
            
            print(f"Ingested {i+1}/{len(publications)}: {pub['title']}")

        print("✅ Full Data Ingestion Complete.")
        
    except Exception as e:
        print(f"Fatal error during ingestion: {e}")
        
    finally:
        if mongo_client:
            mongo_client.close()
        if neo4j_driver:
            await neo4j_driver.close()

if __name__ == "__main__":
    asyncio.run(main_ingest_process())