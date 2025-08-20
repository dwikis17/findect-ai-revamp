from pinecone import Pinecone
import time
from typing import List, Dict, Any, Optional
from app.config import settings
from app.utils.exceptions import PineconeConnectionError, IndexNotFoundError, UpsertError, SearchError

class PineconeService:
    def __init__(self):
        try:
            self.pc = Pinecone(api_key=settings.pinecone_api_key)
            self.index_name = settings.index_name
            self.namespace = settings.namespace
            self._ensure_index_exists()
            self.index = self.pc.Index(self.index_name)
        except Exception as e:
            raise PineconeConnectionError(f"Failed to initialize Pinecone: {str(e)}")
    
    def _ensure_index_exists(self):
        def _index_exists(name: str) -> bool:
            try:
                # Pinecone v5: list indexes and use names() helper if available
                if hasattr(self.pc, "list_indexes"):
                    listing = self.pc.list_indexes()
                    if hasattr(listing, "names"):
                        return name in set(listing.names())
                    # Fallback: derive names manually
                    items = list(listing) if listing is not None else []
                    names = []
                    for item in items:
                        if isinstance(item, str):
                            names.append(item)
                        elif isinstance(item, dict):
                            n = item.get("name")
                            if n:
                                names.append(n)
                        else:
                            n = getattr(item, "name", None)
                            if n:
                                names.append(n)
                    return name in set(names)
                # Fallback: try describe_index if available
                if hasattr(self.pc, "describe_index"):
                    try:
                        self.pc.describe_index(name)
                        return True
                    except Exception:
                        return False
            except Exception:
                return False

        if not _index_exists(self.index_name):
            try:
                if hasattr(self.pc, "create_index_for_model"):
                    self.pc.create_index_for_model(
                        name=self.index_name,
                        cloud="aws",
                        region="us-east-1",
                        embed={
                            "model": "llama-text-embed-v2",
                            "field_map": {"text": "chunk_text"}
                        }
                    )
                else:
                    # If SDK does not have create_index_for_model, instruct upgrade
                    raise RuntimeError(
                        "Installed pinecone SDK lacks create_index_for_model; upgrade to v5+ or adjust index creation."
                    )
                time.sleep(10)  # Wait for index to be ready
            except Exception as e:
                # Ignore already-exists errors
                msg = str(e).lower()
                if "already exists" in msg or "409" in msg:
                    return
                raise PineconeConnectionError(f"Failed to create index: {str(e)}")
    
    def search(self, query: str, top_k: int = 5, filters: Optional[Dict] = None, 
               rerank: Optional[Dict] = None, fields: Optional[List[str]] = None) -> Dict[str, Any]:
        try:
            search_params = {
                "namespace": self.namespace,
                "query": {
                    "top_k": top_k,
                    "inputs": {"text": query}
                }
            }
            
            if filters:
                search_params["query"]["filter"] = filters
            
            if fields:
                search_params["fields"] = fields
            
            if rerank:
                search_params["rerank"] = {
                    "model": rerank.get("model", "bge-reranker-v2-m3"),
                    "top_n": rerank.get("top_n", top_k),
                    "rank_fields": rerank.get("rank_fields", ["chunk_text"])
                }
            
            return self.index.search(**search_params)
        except Exception as e:
            raise SearchError(f"Search failed: {str(e)}")
    
    def upsert_records(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            print(f"Upserting {len(records)} records into namespace {self.namespace}")
            # Remove keys with None values to satisfy Pinecone's type constraints
            sanitized: List[Dict[str, Any]] = []
            for r in records:
                sanitized.append({k: v for k, v in r.items() if v is not None})
            print(f"Records: {sanitized}")
            result = self.index.upsert_records(namespace=self.namespace, records=sanitized)
            time.sleep(2)  # Allow time for indexing
            return result
        except Exception as e:
            print(f"Upsert failed: {str(e)}")
            raise UpsertError(f"Upsert failed: {str(e)}")
    
    def update_metadata(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            result = self.index.update_records(namespace=self.namespace, records=records)
            time.sleep(1)  # Allow time for update
            return result
        except Exception as e:
            raise UpsertError(f"Metadata update failed: {str(e)}")
    
    def get_index_stats(self) -> Dict[str, Any]:
        try:
            return self.index.describe_index_stats()
        except Exception as e:
            raise PineconeConnectionError(f"Failed to get index stats: {str(e)}")

