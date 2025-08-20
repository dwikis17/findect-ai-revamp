from typing import Dict, Any, List, Optional
from app.services.pinecone_service import PineconeService
from app.models.requests import SearchRequest, UpsertRequest, UpdateMetadataRequest, QARequest, RecommendRequest
from app.models.responses import SearchResponse, SearchHit, QAResponse, QASource, RecommendResponse, RecommendedCandidate
from app.services.llm_service import LLMService
from app.services.prompt_builder import build_rag_messages, build_query_from_profile_messages, build_recommendations_messages

class SearchService:
    def __init__(self):
        self.pinecone_service = PineconeService()
        # LLM service is optional; instantiate lazily in qa() to allow service to run without OPENAI keys
        self._llm_service: LLMService | None = None
    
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

    def _get_llm(self) -> LLMService:
        if self._llm_service is None:
            self._llm_service = LLMService()
        return self._llm_service

    def qa(self, request: QARequest) -> QAResponse:
        # Ensure we have content fields for the prompt
        fields = [
            "chunk_text",
            "visible_events",
            "attendee_id",
            "user_id",
            "skills",
            "seniority",
            "profession",
        ]

        results = self.pinecone_service.search(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters,
            rerank=request.rerank,
            fields=fields,
        )

        raw_hits = results.get("result", {}).get("hits", [])
        if not raw_hits:
            return QAResponse(answer="I don't know based on the available context.", sources=[], query=request.query)

        messages = build_rag_messages(request.query, raw_hits)
        answer = self._get_llm().generate(messages)

        sources: list[QASource] = []
        if request.include_sources:
            for hit in raw_hits:
                sources.append(
                    QASource(
                        id=hit.get("_id") or hit.get("id"),
                        score=hit.get("_score") or hit.get("score"),
                        fields=hit.get("fields"),
                    )
                )

        return QAResponse(answer=answer, sources=sources, query=request.query)

    def recommend(self, request: RecommendRequest) -> RecommendResponse:
        # 1) LLM: generate a concise query from profile & motivations
        query_messages = build_query_from_profile_messages(request.profile, request.motivations)
        generated_query = self._get_llm().generate(query_messages).strip().strip('"')
        if not generated_query:
            generated_query = "people with similar interests"

        # 2) RAG: search top_k and rerank to top N (default 3), return the top N
        fields = [
            "chunk_text",
            "visible_events",
            "attendee_id",
            "user_id",
            "skills",
            "seniority",
            "profession",
        ]
        # Exclude recommending the requester themself
        profile_user_id = None
        profile_attendee_id = None
        try:
            profile_user_id = request.profile.get("user_id")
            profile_attendee_id = request.profile.get("attendee_id")
        except Exception:
            profile_user_id = None
            profile_attendee_id = None

        base_filter = request.filters or {}
        exclusion_clauses: list[dict] = []
        if profile_user_id:
            exclusion_clauses.append({"user_id": {"$ne": profile_user_id}})
        if profile_attendee_id:
            exclusion_clauses.append({"attendee_id": {"$ne": profile_attendee_id}})

        composed_filter = None
        if base_filter and exclusion_clauses:
            composed_filter = {"$and": [base_filter] + exclusion_clauses}
        elif exclusion_clauses:
            composed_filter = {"$and": exclusion_clauses} if len(exclusion_clauses) > 1 else exclusion_clauses[0]
        else:
            composed_filter = base_filter if base_filter else None

        rerank = {"model": "bge-reranker-v2-m3", "top_n": request.rerank_top_n, "rank_fields": ["chunk_text"]}
        results = self.pinecone_service.search(
            query=generated_query,
            top_k=request.top_k,
            filters=composed_filter,
            rerank=rerank,
            fields=fields,
        )
        raw_hits = results.get("result", {}).get("hits", [])
        # Post-filter safety: remove hits matching requester ids
        if raw_hits and (profile_user_id or profile_attendee_id):
            filtered_hits = []
            for h in raw_hits:
                f = h.get("fields") or {}
                if profile_user_id and f.get("user_id") == profile_user_id:
                    continue
                if profile_attendee_id and f.get("attendee_id") == profile_attendee_id:
                    continue
                filtered_hits.append(h)
            raw_hits = filtered_hits
        top_hits = raw_hits[: request.rerank_top_n] if raw_hits else []

        # 3) LLM: generate tailored reasons for each top candidate
        if not top_hits:
            return RecommendResponse(query=generated_query, candidates=[])

        reasons_messages = build_recommendations_messages(generated_query, top_hits, request.profile, request.motivations)
        reasons_json = self._get_llm().generate(reasons_messages)

        # Basic robust parse: attempt to locate a JSON object
        import json, re
        match = re.search(r"\{[\s\S]*\}", reasons_json)
        obj = {"candidates": []}
        if match:
            try:
                obj = json.loads(match.group(0))
            except Exception:
                obj = {"candidates": []}

        reasoning_map = {}
        for item in obj.get("candidates", []):
            cid = str(item.get("id", "")).strip()
            if cid:
                reasoning_map[cid] = str(item.get("reasoning", "")).strip()

        candidates: list[RecommendedCandidate] = []
        for h in top_hits:
            cid = h.get("_id") or h.get("id")
            candidates.append(
                RecommendedCandidate(
                    id=cid,
                    score=h.get("_score") or h.get("score"),
                    reasoning=reasoning_map.get(cid, ""),
                    fields=h.get("fields"),
                )
            )

        return RecommendResponse(query=generated_query, candidates=candidates)

