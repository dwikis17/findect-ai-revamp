from typing import Dict, Any, List, Optional
from app.services.pinecone_service import PineconeService
from app.models.requests import SearchRequest, UpsertRequest, UpdateMetadataRequest
from app.models.responses import SearchResponse, SearchHit

class SearchService:
    def __init__(self):
        self.pinecone_service = PineconeService()
    
    def _build_combined_text(self, record: Dict[str, Any]) -> str:
        parts: List[str] = []
        # Include primary free text first if present
        base_text = record.get("chunk_text")
        if base_text:
            parts.append(str(base_text))
        # Add other fields (excluding visible_events which should remain metadata)
        if record.get("profession"):
            parts.append(f"Profession: {record['profession']}")
        if record.get("seniority"):
            parts.append(f"Seniority: {record['seniority']}")
        skills = record.get("skills")
        if isinstance(skills, list) and skills:
            parts.append("Skills: " + ", ".join(map(str, skills)))
        if record.get("attendee_id"):
            parts.append(f"Attendee ID: {record['attendee_id']}")
        if record.get("user_id"):
            parts.append(f"User ID: {record['user_id']}")
        # Join with separators to create a single chunk for embedding
        return " | ".join(parts)

    def search(self, request: SearchRequest) -> SearchResponse:
        # Default fields to return
        fields = [
            "visible_events",
            "attendee_id",
            "user_id",
            "skills",
            "seniority",
            "profession",
            "chunk_text",
        ]
        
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
        # Convert request to records format and collapse all fields into chunk_text
        # Keep only id, chunk_text, and visible_events as metadata
        records_to_upsert: List[Dict[str, Any]] = []
        for record in request.records:
            record_dict = record.model_dump(exclude_none=True)
            combined_text = self._build_combined_text(record_dict)
            upsert_record: Dict[str, Any] = {
                "id": record_dict["id"],
                "chunk_text": combined_text,
            }
            if "visible_events" in record_dict:
                upsert_record["visible_events"] = record_dict["visible_events"]
            if "attendee_id" in record_dict:
                upsert_record["attendee_id"] = record_dict["attendee_id"]
            if "user_id" in record_dict:
                upsert_record["user_id"] = record_dict["user_id"]
            records_to_upsert.append(upsert_record)

        return self.pinecone_service.upsert_records(records_to_upsert)
    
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

