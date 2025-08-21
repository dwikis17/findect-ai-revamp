from fastapi import APIRouter, HTTPException
from app.models.requests import SearchRequest, UpsertRequest, UpdateMetadataRequest, QARequest, RecommendRequest, ProcessAttendeeRequest, AttendeeRecommendationRequest
from app.models.responses import SearchResponse, HealthResponse, UpsertResponse, UpdateResponse, QAResponse, RecommendResponse, ProcessAttendeeResponse, AttendeeRecommendationResponse
from app.services.search_service import SearchService

router = APIRouter()
search_service = SearchService()

@router.post("/search", response_model=SearchResponse)
async def search_endpoint(request: SearchRequest):
    """Semantic search with optional filtering and reranking"""
    try:
        return search_service.search(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upsert", response_model=UpsertResponse)
async def upsert_endpoint(request: UpsertRequest):
    """Add or update records in the vector database"""
    try:
        result = search_service.upsert(request)
        return UpsertResponse(
            message="Records upserted successfully",
            upserted_count=len(request.records)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/update-metadata", response_model=UpdateResponse)
async def update_metadata_endpoint(request: UpdateMetadataRequest):
    """Update metadata without re-embedding"""
    try:
        result = search_service.update_metadata(request)
        return UpdateResponse(
            message="Metadata updated successfully",
            updated_count=len(request.records)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health", response_model=HealthResponse)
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

@router.post("/qa", response_model=QAResponse)
async def qa_endpoint(request: QARequest):
    """RAG QA endpoint: retrieve from Pinecone and synthesize answer with ChatGPT"""
    try:
        return search_service.qa(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/recommend", response_model=RecommendResponse)
async def recommend_endpoint(request: RecommendRequest):
    """Recommendation endpoint: LLM generates query, RAG retrieves+rERANKS, LLM explains reasons per candidate."""
    try:
        return search_service.recommend(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# New AI Attendees endpoints
@router.post("/ai/attendees/process", response_model=ProcessAttendeeResponse)
async def process_attendee_endpoint(request: ProcessAttendeeRequest):
    """Process attendee data and store in vector database for AI processing"""
    try:
        return search_service.process_attendee(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai/attendees/recommendations", response_model=AttendeeRecommendationResponse)
async def attendee_recommendations_endpoint(request: AttendeeRecommendationRequest):
    """Generate networking recommendations for an attendee based on their profile and other attendees in the same event"""
    try:
        return search_service.get_attendee_recommendations(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

