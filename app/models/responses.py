from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class SearchHit(BaseModel):
    id: str
    score: float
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

class QASource(BaseModel):
    id: str
    score: float
    fields: Optional[Dict[str, Any]] = None

class QAResponse(BaseModel):
    answer: str
    sources: Optional[List[QASource]] = None
    query: str

class RecommendedCandidate(BaseModel):
    id: str
    score: float
    reasoning: str
    fields: Optional[Dict[str, Any]] = None

class RecommendResponse(BaseModel):
    query: str
    candidates: List[RecommendedCandidate]

# New AI Attendees response models
class ProcessAttendeeResponse(BaseModel):
    message: str
    status: str

class AttendeeRecommendation(BaseModel):
    sourceAttendeeId: str
    targetAttendeeId: str
    score: float
    reasoning: str

class AttendeeRecommendationResponse(BaseModel):
    eventId: str
    recommendations: List[AttendeeRecommendation]

