"""
NLP processing endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import List
import time

from app.models.schemas import (
    TextProcessRequest,
    TextProcessResponse,
    BatchProcessRequest,
    BatchProcessResponse,
)
from app.services.nlp import preprocessor, ner_service, re_service
from app.services.graph import neo4j_service

router = APIRouter()


@router.post("/process-text", response_model=TextProcessResponse)
async def process_text(request: TextProcessRequest):
    """
    Process Vietnamese text and extract knowledge
    
    - **text**: Vietnamese text to process
    - **extract_entities**: Whether to extract named entities
    - **extract_relations**: Whether to extract relations
    - **save_to_graph**: Whether to save to Neo4j graph
    """
    start_time = time.time()
    
    try:
        # Preprocess text
        cleaned_text, tokens = preprocessor.preprocess(request.text)
        
        entities = []
        relations = []
        triplets = []
        
        # Extract entities
        if request.extract_entities:
            entities = ner_service.extract_entities(cleaned_text, tokens)
        
        # Extract relations
        if request.extract_relations and entities:
            relations, triplets = re_service.extract_relations(cleaned_text, entities)
        
        # Save to graph
        if request.save_to_graph and triplets:
            saved_count = neo4j_service.save_triplets(triplets)
            print(f"Saved {saved_count}/{len(triplets)} triplets to graph")
        
        processing_time = time.time() - start_time
        
        return TextProcessResponse(
            success=True,
            text=cleaned_text,
            entities=entities,
            relations=relations,
            triplets=triplets,
            processing_time=processing_time,
            message=f"Processed successfully. Found {len(entities)} entities and {len(relations)} relations."
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@router.post("/batch-process", response_model=BatchProcessResponse)
async def batch_process(request: BatchProcessRequest):
    """
    Process multiple texts in batch
    
    - **texts**: List of Vietnamese texts to process
    - **extract_entities**: Whether to extract named entities
    - **extract_relations**: Whether to extract relations
    - **save_to_graph**: Whether to save to Neo4j graph
    """
    try:
        import uuid
        job_id = str(uuid.uuid4())
        
        # In production, this should be async with Celery or similar
        # For now, we'll process synchronously
        
        total_entities = 0
        total_relations = 0
        
        for text in request.texts:
            cleaned_text, tokens = preprocessor.preprocess(text)
            
            if request.extract_entities:
                entities = ner_service.extract_entities(cleaned_text, tokens)
                total_entities += len(entities)
                
                if request.extract_relations:
                    relations, triplets = re_service.extract_relations(cleaned_text, entities)
                    total_relations += len(relations)
                    
                    if request.save_to_graph:
                        neo4j_service.save_triplets(triplets)
        
        return BatchProcessResponse(
            success=True,
            job_id=job_id,
            total_texts=len(request.texts),
            status="completed",
            message=f"Processed {len(request.texts)} texts. Found {total_entities} entities and {total_relations} relations."
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch processing error: {str(e)}")


@router.get("/processing-status/{job_id}")
async def get_processing_status(job_id: str):
    """Get processing status for batch job"""
    # In production, this would query a job queue
    return {
        "job_id": job_id,
        "status": "completed",
        "progress": 100.0,
        "message": "Job completed successfully"
    }
