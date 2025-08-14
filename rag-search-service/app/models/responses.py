from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class SearchHit(BaseModel):
    _id: str
    _score: float
    fields: Optional[Dict[str, Any]] = None

class SearchResponse(BaseModel):
    hits: List[SearchHit]
    total_results: int
    query: str

class HealthResponse(BaseModel):
    status: str
    index_name: str
    namespace: str

class ErrorResponse(BaseModel):
    error: str
    detail: str

class UpsertResponse(BaseModel):
    message: str
    upserted_count: int

class UpdateResponse(BaseModel):
    message: str
    updated_count: int

