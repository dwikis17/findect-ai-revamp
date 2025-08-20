from pydantic import BaseModel
from typing import Dict, List, Optional, Any

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    filters: Optional[Dict[str, Any]] = None
    rerank: Optional[Dict[str, Any]] = None
    include_metadata: Optional[bool] = True

class UpsertRecord(BaseModel):
    id: str
    chunk_text: str
    attendee_id: Optional[str] = None
    user_id: Optional[str] = None
    visible_events: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    seniority: Optional[str] = None
    profession: Optional[str] = None

class UpsertRequest(BaseModel):
    records: List[UpsertRecord]

class UpdateMetadataRecord(BaseModel):
    id: str
    visible_events: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    seniority: Optional[str] = None
    profession: Optional[str] = None

class UpdateMetadataRequest(BaseModel):
    records: List[UpdateMetadataRecord]

class QARequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    filters: Optional[Dict[str, Any]] = None
    rerank: Optional[Dict[str, Any]] = None
    include_sources: Optional[bool] = True

class RecommendRequest(BaseModel):
    profile: Dict[str, Any]
    motivations: Optional[Dict[str, Any]] = None
    top_k: int = 10
    rerank_top_n: int = 3
    filters: Optional[Dict[str, Any]] = None

