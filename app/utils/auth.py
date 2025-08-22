from fastapi import HTTPException, Depends, Header
from typing import Annotated
from app.config import settings


async def verify_api_token(
    authorization: Annotated[str | None, Header()] = None
) -> bool:
    """
    Verify the API token from the Authorization header.
    
    Expected format: 'Bearer <token>' or just '<token>'
    """
    if not settings.api_token:
        # If no API token is configured, allow all requests
        return True
    
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authorization header is required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Handle both "Bearer <token>" and "<token>" formats
    if authorization.startswith("Bearer "):
        token = authorization[7:]  # Remove "Bearer " prefix
    else:
        token = authorization
    
    if token != settings.api_token:
        raise HTTPException(
            status_code=403,
            detail="Invalid API token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return True


# Dependency that can be used in route decorators
api_token_auth = Depends(verify_api_token)
