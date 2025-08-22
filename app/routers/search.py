from fastapi import APIRouter, HTTPException
from app.models.requests import ProcessAttendeeRequest, AttendeeRecommendationRequest
from app.models.responses import HealthResponse, ProcessAttendeeResponse, AttendeeRecommendationResponse
from app.services.search_service import SearchService
from app.utils.auth import api_token_auth

router = APIRouter()
search_service = SearchService()

@router.get("/health", response_model=HealthResponse, dependencies=[api_token_auth])
async def health_endpoint():
    """Health check endpoint"""
    try:
        health = search_service.get_health()
        return HealthResponse(
            status="healthy",
            index_name=search_service.pinecone_service.index_name,
            namespace=search_service.pinecone_service.namespace
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

# AI Attendees endpoints
@router.post("/ai/attendees/process", response_model=ProcessAttendeeResponse, dependencies=[api_token_auth])
async def process_attendee_endpoint(request: ProcessAttendeeRequest):
    """Process attendee data and store in vector database for AI processing"""
    try:
        return search_service.process_attendee(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai/attendees/recommendations", response_model=AttendeeRecommendationResponse, dependencies=[api_token_auth])
async def attendee_recommendations_endpoint(request: AttendeeRecommendationRequest):
    """Generate networking recommendations for an attendee based on their profile and other attendees in the same event"""
    try:
        return search_service.get_attendee_recommendations(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

