from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Dict, Any, List
from app.db.neo4j_db import get_neo4j_driver
from app.models.graph_models import KnowledgeGraph
from neo4j import AsyncGraphDatabase

router = APIRouter(prefix="/insights", tags=["Insights"])

@router.get("/knowledge-graph", response_model=KnowledgeGraph)
async def get_knowledge_graph(
    driver: AsyncGraphDatabase = Depends(get_neo4j_driver),
    limit: int = Query(50, ge=1, le=200)
):
    query = """
    MATCH (n)-[r]->(m)
    RETURN n, r, m
    LIMIT $limit
    """
    try:
        results = await driver.execute_query(query, limit=limit)
        graph_data = {"nodes": [], "edges": []}

        nodes_seen = set()
        for row in results[0]:
            n = row['n']
            m = row['m']
            r = row['r']

            if n.element_id not in nodes_seen:
                graph_data["nodes"].append({"id": n.element_id, "labels": list(n.labels), "properties": dict(n)})
                nodes_seen.add(n.element_id)
            
            if m.element_id not in nodes_seen:
                graph_data["nodes"].append({"id": m.element_id, "labels": list(m.labels), "properties": dict(m)})
                nodes_seen.add(m.element_id)
            
            graph_data["edges"].append({"source": n.element_id, "target": m.element_id, "type": r.type, "properties": dict(r)})
        return graph_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

@router.get("/search")
async def search_publications_by_keyword(
    query: str,
    driver: AsyncGraphDatabase = Depends(get_neo4j_driver)
):
    neo4j_query = """
    MATCH (p:Publication)-[]->(e:Entity)
    WHERE toLower(e.name) CONTAINS toLower($query)
    RETURN p.title AS title, e.name AS entity_name
    LIMIT 10
    """
    try:
        results = await driver.execute_query(neo4j_query, query=query)
        search_results = [
            {"title": row["title"], "entity": row["entity_name"]}
            for row in results[0]
        ]
        return {"results": search_results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")