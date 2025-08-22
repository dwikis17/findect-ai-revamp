from pydantic import BaseModel
from typing import Dict, List, Optional, Any

# AI Attendees models
class Answer(BaseModel):
    question: str
    questionType: str
    answerLabel: Optional[str] = None
    rank: Optional[int] = None
    weight: Optional[float] = None
    textValue: Optional[str] = None
    numberValue: Optional[float] = None
    dateValue: Optional[str] = None

class Profession(BaseModel):
    name: str
    categoryName: str

class GoalsCategory(BaseModel):
    name: str

class Attendee(BaseModel):
    attendeeId: str
    nickname: str
    profession: Optional[Profession] = None
    goalsCategory: Optional[GoalsCategory] = None
    answers: List[Answer]

class ProcessAttendeeRequest(BaseModel):
    eventId: str
    attendee: Attendee

class AttendeeRecommendationRequest(BaseModel):
    eventId: str
    attendee: Attendee

