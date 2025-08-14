from typing import Dict, Any, List, Optional
from app.services.pinecone_service import PineconeService
from app.models.requests import SearchRequest, UpsertRequest, UpdateMetadataRequest
from app.models.responses import SearchResponse, SearchHit

class SearchService:
    def __init__(self):
        self.pinecone_service = PineconeService()
    
    def search(self, request: SearchRequest) -> SearchResponse:
        # Default fields to return
        fields = ["visible_events", "skills", "seniority", "profession", "chunk_text"]
        
        # Perform search
        results = self.pinecone_service.search(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters,
            rerank=request.rerank,
            fields=fields if request.include_metadata else None
        )
        
        # Convert to response format
        hits = []
        for hit in results["result"]["hits"]:
            search_hit = SearchHit(
                id=hit.get("_id") or hit.get("id"),
                score=hit.get("_score") or hit.get("score"),
                fields=hit.get("fields") if request.include_metadata else None
            )
            hits.append(search_hit)
        
        return SearchResponse(
            hits=hits,
            total_results=len(hits),
            query=request.query
        )
    
    def upsert(self, request: UpsertRequest) -> Dict[str, Any]:
        # Convert request to records format
        records = []
        for record in request.records:
            # Exclude None fields to avoid Pinecone rejecting nulls
            record_dict = record.model_dump(exclude_none=True)
            records.append(record_dict)
        
        return self.pinecone_service.upsert_records(records)
    
    def update_metadata(self, request: UpdateMetadataRequest) -> Dict[str, Any]:
        # Convert request to update format
        updates = []
        for record in request.records:
            update_dict = record.model_dump(exclude_none=True)
            updates.append(update_dict)
        
        return self.pinecone_service.update_metadata(updates)
    
    def get_health(self) -> Dict[str, Any]:
        stats = self.pinecone_service.get_index_stats()
        return {
            "status": "healthy",
            "index_stats": stats
        }

