"""
Pydantic schemas for request/response models
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class EntityType(str, Enum):
    """Entity types"""
    PERSON = "PERSON"
    ORGANIZATION = "ORGANIZATION"
    LOCATION = "LOCATION"
    DATE = "DATE"
    MONEY = "MONEY"
    EVENT = "EVENT"
    OTHER = "OTHER"


class RelationType(str, Enum):
    """Relation types"""
    WORK_FOR = "WORK_FOR"
    LOCATED_IN = "LOCATED_IN"
    BORN_IN = "BORN_IN"
    PARTICIPATE_IN = "PARTICIPATE_IN"
    LEAD_BY = "LEAD_BY"
    HAPPEN_AT = "HAPPEN_AT"
    MEMBER_OF = "MEMBER_OF"
    OTHER = "OTHER"


# Request Models
class TextProcessRequest(BaseModel):
    """Request model for text processing"""
    text: str = Field(..., description="Vietnamese text to process", max_length=10000)
    extract_entities: bool = Field(True, description="Extract named entities")
    extract_relations: bool = Field(True, description="Extract relations")
    save_to_graph: bool = Field(True, description="Save to knowledge graph")


class BatchProcessRequest(BaseModel):
    """Request model for batch processing"""
    texts: List[str] = Field(..., description="List of texts to process")
    extract_entities: bool = True
    extract_relations: bool = True
    save_to_graph: bool = True


class GraphQueryRequest(BaseModel):
    """Request model for graph query"""
    cypher_query: str = Field(..., description="Cypher query string")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Query parameters")


# Response Models
class Entity(BaseModel):
    """Entity model"""
    text: str = Field(..., description="Entity text")
    type: EntityType = Field(..., description="Entity type")
    start: int = Field(..., description="Start position in text")
    end: int = Field(..., description="End position in text")
    confidence: float = Field(..., description="Confidence score", ge=0.0, le=1.0)


class Relation(BaseModel):
    """Relation model"""
    subject: str = Field(..., description="Subject entity")
    predicate: RelationType = Field(..., description="Relation type")
    object: str = Field(..., description="Object entity")
    confidence: float = Field(..., description="Confidence score", ge=0.0, le=1.0)
    context: Optional[str] = Field(None, description="Context sentence")


class KnowledgeTriplet(BaseModel):
    """Knowledge triplet (S-P-O)"""
    subject: Entity
    predicate: RelationType
    object: Entity
    confidence: float
    source_text: Optional[str] = None


class TextProcessResponse(BaseModel):
    """Response model for text processing"""
    success: bool
    text: str
    entities: List[Entity]
    relations: List[Relation]
    triplets: List[KnowledgeTriplet]
    processing_time: float = Field(..., description="Processing time in seconds")
    message: Optional[str] = None


class BatchProcessResponse(BaseModel):
    """Response model for batch processing"""
    success: bool
    job_id: str
    total_texts: int
    status: str
    message: str


class ProcessingStatus(BaseModel):
    """Processing status model"""
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: float = Field(..., ge=0.0, le=100.0)
    total_texts: int
    processed_texts: int
    created_at: datetime
    updated_at: datetime
    result: Optional[Dict[str, Any]] = None


class GraphNode(BaseModel):
    """Graph node model"""
    id: str
    label: str
    type: EntityType
    properties: Dict[str, Any]


class GraphEdge(BaseModel):
    """Graph edge model"""
    id: str
    source: str
    target: str
    type: RelationType
    properties: Dict[str, Any]


class GraphData(BaseModel):
    """Graph data model"""
    nodes: List[GraphNode]
    edges: List[GraphEdge]


class GraphQueryResponse(BaseModel):
    """Response model for graph query"""
    success: bool
    data: GraphData
    query_time: float
    message: Optional[str] = None


class GraphStats(BaseModel):
    """Graph statistics model"""
    total_nodes: int
    total_edges: int
    node_types: Dict[str, int]
    edge_types: Dict[str, int]
    avg_degree: float
    density: float


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    services: Dict[str, str]  # service_name: status
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: datetime
