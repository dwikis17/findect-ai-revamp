from typing import List, Dict
from openai import OpenAI
from app.config import settings
from app.utils.exceptions import LLMUnavailableError, LLMError


class LLMService:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise LLMUnavailableError("OPENAI_API_KEY is not set. Provide it via environment or .env to use the QA endpoint.")
        try:
            self.client = OpenAI(api_key=settings.openai_api_key)
        except Exception as e:
            raise LLMUnavailableError(str(e))

    def generate(self, messages: List[Dict[str, str]], use_json: bool = False) -> str:
        try:
            kwargs = {
                "model": settings.openai_model,
                "messages": messages,
                "temperature": settings.openai_temperature,
                "max_tokens": settings.openai_max_output_tokens,
            }
            
            # Only use JSON format when explicitly requested
            if use_json:
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content or ""
        except Exception as e:
            raise LLMError(str(e))


