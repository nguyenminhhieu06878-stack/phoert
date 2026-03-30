"""
System endpoints (health, metrics, etc.)
"""
from fastapi import APIRouter
from datetime import datetime

from app.models.schemas import HealthResponse
from app.core.config import settings
from app.services.graph import neo4j_service
from app.services.nlp import ner_service

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns the health status of the system and its services
    """
    services = {}
    
    # Check Neo4j
    try:
        if neo4j_service.connected:
            services["neo4j"] = "healthy"
        else:
            neo4j_service.connect()
            services["neo4j"] = "healthy" if neo4j_service.connected else "unhealthy"
    except:
        services["neo4j"] = "unhealthy"
    
    # Check NER service
    services["ner_model"] = "loaded" if ner_service.loaded else "not_loaded"
    
    # Overall status
    overall_status = "healthy" if all(
        s in ["healthy", "loaded"] for s in services.values()
    ) else "degraded"
    
    return HealthResponse(
        status=overall_status,
        version=settings.APP_VERSION,
        services=services,
        timestamp=datetime.now()
    )


@router.get("/metrics")
async def get_metrics():
    """
    Get system metrics
    
    Returns performance and usage metrics
    """
    try:
        graph_stats = neo4j_service.get_graph_stats()
        
        return {
            "success": True,
            "metrics": {
                "graph": {
                    "total_nodes": graph_stats.total_nodes,
                    "total_edges": graph_stats.total_edges,
                    "node_types": graph_stats.node_types,
                    "edge_types": graph_stats.edge_types,
                },
                "system": {
                    "version": settings.APP_VERSION,
                    "environment": settings.ENVIRONMENT,
                }
            },
            "timestamp": datetime.now()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now()
        }


@router.get("/info")
async def get_info():
    """Get system information"""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "features": {
            "nlp_processing": True,
            "entity_recognition": True,
            "relation_extraction": True,
            "knowledge_graph": True,
            "graph_visualization": True,
        },
        "supported_entity_types": [
            "PERSON", "ORGANIZATION", "LOCATION", 
            "DATE", "MONEY", "EVENT"
        ],
        "supported_relation_types": [
            "WORK_FOR", "LOCATED_IN", "BORN_IN",
            "PARTICIPATE_IN", "LEAD_BY", "HAPPEN_AT"
        ]
    }
