from fastapi import HTTPException

class PineconeConnectionError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=503, detail=f"Pinecone connection error: {detail}")

class SearchError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=f"Search error: {detail}")

class UpsertError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=f"Upsert error: {detail}")

class IndexNotFoundError(HTTPException):
    def __init__(self, index_name: str):
        super().__init__(status_code=404, detail=f"Index '{index_name}' not found")

class LLMUnavailableError(HTTPException):
    def __init__(self, detail: str = "OpenAI API key is missing or invalid"):
        super().__init__(status_code=503, detail=f"LLM unavailable: {detail}")

class LLMError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=f"LLM error: {detail}")

