from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class KnowledgeGraph(BaseModel):
    id: str
    labels: List[str]
    properties: Dict[str, Any]

class KnowledgeGraph(BaseModel):
    source: str
    target: str
    type: str
    properties: Dict[str, Any]

class KnowledgeGraph(BaseModel):
    nodes: List[KnowledgeGraph]
    edges: List[KnowledgeGraph]