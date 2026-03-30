"""
API v1 router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import nlp, graph, system

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    nlp.router,
    prefix="/nlp",
    tags=["NLP Processing"]
)

api_router.include_router(
    graph.router,
    prefix="/graph",
    tags=["Knowledge Graph"]
)

api_router.include_router(
    system.router,
    tags=["System"]
)
