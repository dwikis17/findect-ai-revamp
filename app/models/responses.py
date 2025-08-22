from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class HealthResponse(BaseModel):
    status: str
    index_name: str
    namespace: str

# AI Attendees response models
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

