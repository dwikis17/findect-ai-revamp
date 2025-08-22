from typing import Dict, Any, List, Optional
from app.services.pinecone_service import PineconeService
from app.models.requests import ProcessAttendeeRequest, AttendeeRecommendationRequest
from app.models.responses import ProcessAttendeeResponse, AttendeeRecommendationResponse
from app.services.llm_service import LLMService
from app.services.prompt_builder import build_query_from_profile_messages, build_recommendations_messages

class SearchService:
    def __init__(self):
        self.pinecone_service = PineconeService()
        # LLM service is optional; instantiate lazily
        self._llm_service: LLMService | None = None
    
    def _build_attendee_chunk_text(self, attendee: Dict[str, Any]) -> str:
        """Build chunk text from attendee data, excluding null fields"""
        parts: List[str] = []
        
        # Add basic info (nickname is always provided)
        parts.append(f"Nickname: {attendee['nickname']}")
        
        # Add profession info if not null
        profession = attendee.get("profession")
        if profession and profession.get("name"):
            parts.append(f"Profession: {profession['name']}")
            if profession.get("categoryName"):
                parts.append(f"Category: {profession['categoryName']}")
        
        # Add goals category if not null
        goals = attendee.get("goalsCategory")
        if goals and goals.get("name"):
            parts.append(f"Goals: {goals['name']}")
        
        # Add answers, filtering out null values
        answers = attendee.get("answers", [])
        if answers:
            answer_parts = []
            for answer in answers:
                if answer.get("textValue"):
                    answer_parts.append(f"Q: {answer['question']} A: {answer['textValue']}")
                elif answer.get("answerLabel"):
                    answer_parts.append(f"Q: {answer['question']} A: {answer['answerLabel']}")
                elif answer.get("numberValue") is not None:
                    answer_parts.append(f"Q: {answer['question']} A: {answer['numberValue']}")
                elif answer.get("dateValue"):
                    answer_parts.append(f"Q: {answer['question']} A: {answer['dateValue']}")
                elif answer.get("rank") is not None:
                    answer_parts.append(f"Q: {answer['question']} A: Rank {answer['rank']}")
            
            if answer_parts:
                parts.append("Answers: " + " | ".join(answer_parts))
        
        return " | ".join(parts)

    def get_health(self) -> Dict[str, Any]:
        stats = self.pinecone_service.get_index_stats()
        return {
            "status": "healthy",
            "index_stats": stats
        }

    def _get_llm(self) -> LLMService:
        if self._llm_service is None:
            self._llm_service = LLMService()
        return self._llm_service

    def process_attendee(self, request: ProcessAttendeeRequest) -> ProcessAttendeeResponse:
        """Process attendee data and store in vector database"""
        try:
            # Build chunk text from attendee data
            attendee_dict = request.attendee.model_dump(exclude_none=True)
            chunk_text = self._build_attendee_chunk_text(attendee_dict)
            
            # Create record for vector store
            record = {
                "id": f"{request.eventId}_{request.attendee.attendeeId}",
                "chunk_text": chunk_text,
                "eventId": request.eventId,
                "attendeeId": request.attendee.attendeeId,
            }
            
            # Add required fields (nickname is always provided)
            record["nickname"] = attendee_dict["nickname"]
            
            # Add profession info if not null
            profession = attendee_dict.get("profession")
            if profession and profession.get("name"):
                record["profession"] = profession["name"]
                if profession.get("categoryName"):
                    record["professionCategory"] = profession["categoryName"]
            
            # Add goals category if not null
            goals = attendee_dict.get("goalsCategory")
            if goals and goals.get("name"):
                record["goalsCategory"] = goals["name"]
            
            # Upsert to vector store
            self.pinecone_service.upsert_records([record])
            
            return ProcessAttendeeResponse(
                message="Attendee data processed successfully",
                status="success"
            )
        except Exception as e:
            return ProcessAttendeeResponse(
                message=f"Failed to process attendee data: {str(e)}",
                status="error"
            )

    def get_attendee_recommendations(self, request: AttendeeRecommendationRequest) -> AttendeeRecommendationResponse:
        """Generate networking recommendations for an attendee"""
        import time
        start_time = time.time()
        
        try:
            # 1) LLM: generate a query from attendee profile
            query_start = time.time()
            attendee_dict = request.attendee.model_dump(exclude_none=True)
            profile = {
                "attendeeId": attendee_dict["attendeeId"],
                "nickname": attendee_dict["nickname"],
                "profession": attendee_dict.get("profession", {}).get("name") if attendee_dict.get("profession") else None,
                "professionCategory": attendee_dict.get("profession", {}).get("categoryName") if attendee_dict.get("profession") else None,
                "goalsCategory": attendee_dict.get("goalsCategory", {}).get("name") if attendee_dict.get("goalsCategory") else None,
                "answers": attendee_dict.get("answers", [])
            }
            
            # Generate query using LLM for better search quality (plain text output)
            query_messages = build_query_from_profile_messages(profile, {"goal": "find networking matches"})
            generated_query = self._get_llm().generate(query_messages, use_json=False).strip().strip('"')
            if not generated_query:
                generated_query = f"professionals with similar interests and goals to {profile['nickname']}"
            
            print(f"🔍 Generated LLM Query: '{generated_query}'")
            
            query_time = time.time() - query_start
            print(f"🔍 Query generation time: {query_time:.3f}s")

            # 2) RAG: search for other attendees in the same event, excluding the requester
            fields = [
                "chunk_text",
                "eventId",
                "attendeeId",
                "profession",
                "professionCategory",
                "goalsCategory",
                "nickname"
            ]
            
            # Filter by event and exclude the requester (primary protection)
            filters = {
                "$and": [
                    {"eventId": request.eventId},
                    {"attendeeId": {"$ne": request.attendee.attendeeId}}
                ]
            }
            
            rerank = {"model": "bge-reranker-v2-m3", "top_n": 5, "rank_fields": ["chunk_text"]}
            
            search_start = time.time()
            results = self.pinecone_service.search(
                query=generated_query,
                top_k=10,
                filters=filters,
                rerank=rerank,
                fields=fields,
            )
            search_time = time.time() - search_start
            
            raw_hits = results.get("result", {}).get("hits", [])
            top_hits = raw_hits[:5] if raw_hits else []
            print(f"🔍 Pinecone search + rerank time: {search_time:.3f}s")
            
            if not top_hits:
                return AttendeeRecommendationResponse(
                    eventId=request.eventId,
                    recommendations=[]
                )

            # 3) LLM: generate networking reasoning for each candidate
            reasoning_start = time.time()
            reasons_messages = build_recommendations_messages(
                generated_query, 
                top_hits, 
                profile, 
                {"goal": "find networking matches for collaboration and mutual benefit"}
            )
            reasons_json = self._get_llm().generate(reasons_messages, use_json=True)
            reasoning_time = time.time() - reasoning_start
            print(f"🔍 Reasoning generation time: {reasoning_time:.3f}s")

            # Parse reasoning JSON
            parsing_start = time.time()
            import json, re
            match = re.search(r"\{[\s\S]*\}", reasons_json)
            obj = {"candidates": []}
            if match:
                try:
                    obj = json.loads(match.group(0))
                except Exception:
                    obj = {"candidates": []}
            
            parsing_time = time.time() - parsing_start
            print(f"🔍 JSON parsing time: {parsing_time:.3f}s")

            # Build recommendations - only include candidates that ChatGPT selected
            # ChatGPT will return exactly min(len(top_hits), 3) candidates
            # Double protection: Pinecone filter + code validation ensures self-recommendation never happens
            building_start = time.time()
            recommendations = []
            for item in obj.get("candidates", []):
                candidate_id = str(item.get("id", "")).strip()
                if candidate_id:
                    # Find the corresponding hit to get the score
                    matching_hit = None
                    for hit in top_hits:
                        hit_id = hit.get("_id") or hit.get("id")
                        if str(hit_id) == candidate_id:
                            matching_hit = hit
                            break
                    
                    if matching_hit:
                        target_attendee_id = matching_hit.get("fields", {}).get("attendeeId")
                        
                        # Double-check: never recommend the requesting user to themselves
                        if target_attendee_id and target_attendee_id != request.attendee.attendeeId:
                            recommendations.append({
                                "sourceAttendeeId": request.attendee.attendeeId,
                                "targetAttendeeId": target_attendee_id,
                                "score": round(matching_hit.get("_score") or matching_hit.get("score") or 0.0, 4),
                                "reasoning": str(item.get("reasoning", "")).strip()
                            })
            
            # Ensure we only return the number of candidates that ChatGPT selected (max 3)
            if len(recommendations) > 3:
                recommendations = recommendations[:3]
            
            building_time = time.time() - building_start
            total_time = time.time() - start_time
            
            print(f"🔍 Recommendation building time: {building_time:.3f}s")
            print(f"🔍 Total endpoint time: {total_time:.3f}s")
            print(f"🔍 Breakdown: Query({query_time:.3f}s) + Search({search_time:.3f}s) + Reasoning({reasoning_time:.3f}s) + Parsing({parsing_time:.3f}s) + Building({building_time:.3f}s)")
            
            return AttendeeRecommendationResponse(
                eventId=request.eventId,
                recommendations=recommendations
            )
        except Exception as e:
            # Return empty recommendations on error
            total_time = time.time() - start_time
            print(f"❌ Error occurred after {total_time:.3f}s: {str(e)}")
            return AttendeeRecommendationResponse(
                eventId=request.eventId,
                recommendations=[]
            )
