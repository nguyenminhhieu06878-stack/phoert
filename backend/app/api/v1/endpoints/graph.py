"""
Knowledge graph endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import time

from app.models.schemas import (
    GraphQueryRequest,
    GraphQueryResponse,
    GraphStats,
    GraphData,
)
from app.services.graph import neo4j_service

router = APIRouter()


@router.get("/entities/{entity_name}")
async def get_entity(entity_name: str):
    """
    Get entity information by name
    
    - **entity_name**: Name of the entity to search
    """
    try:
        entity = neo4j_service.find_entity(entity_name)
        
        if not entity:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        return {
            "success": True,
            "entity": entity
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/relationships/{entity1}/{entity2}")
async def get_relationships(entity1: str, entity2: str):
    """
    Find relationships between two entities
    
    - **entity1**: First entity name
    - **entity2**: Second entity name
    """
    try:
        relations = neo4j_service.find_relations(entity1, entity2)
        
        return {
            "success": True,
            "entity1": entity1,
            "entity2": entity2,
            "relations": relations,
            "count": len(relations)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/entity-neighbors/{entity_name}")
async def get_entity_neighbors(
    entity_name: str,
    depth: int = Query(1, ge=1, le=3, description="Search depth")
):
    """
    Get entity and its neighbors up to specified depth
    
    - **entity_name**: Name of the entity
    - **depth**: How many hops to traverse (1-3)
    """
    try:
        graph_data = neo4j_service.get_entity_neighbors(entity_name, depth)
        
        return {
            "success": True,
            "entity": entity_name,
            "depth": depth,
            "graph": graph_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/graph-query", response_model=GraphQueryResponse)
async def execute_graph_query(request: GraphQueryRequest):
    """
    Execute custom Cypher query on the knowledge graph
    
    - **cypher_query**: Cypher query string
    - **parameters**: Optional query parameters
    """
    start_time = time.time()
    
    try:
        results = neo4j_service.execute_cypher(
            request.cypher_query,
            request.parameters
        )
        
        # Convert results to graph data format
        # Simplified - in production, parse results properly
        graph_data = GraphData(nodes=[], edges=[])
        
        query_time = time.time() - start_time
        
        return GraphQueryResponse(
            success=True,
            data=graph_data,
            query_time=query_time,
            message=f"Query executed successfully. Found {len(results)} results."
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query error: {str(e)}")


@router.get("/graph-stats", response_model=GraphStats)
async def get_graph_stats():
    """
    Get knowledge graph statistics
    
    Returns statistics about nodes, edges, and graph metrics
    """
    try:
        stats = neo4j_service.get_graph_stats()
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.delete("/clear-graph")
async def clear_graph():
    """
    Clear all data from the knowledge graph
    
    ⚠️ WARNING: This will delete all nodes and relationships!
    """
    try:
        neo4j_service.clear_graph()
        
        return {
            "success": True,
            "message": "Graph cleared successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
