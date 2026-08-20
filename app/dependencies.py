from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict, Any

from app.supabase_client import supabase

# FastAPI HTTPBearer Security Scheme (Enables Swagger UI Lock Icon & Authorize Modal)
security_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme)
) -> Dict[str, Any]:
    """
    Reusable Authentication Middleware/Dependency.
    Extracts Bearer token from Authorization header and verifies token with Supabase Auth.
    """
    # Also check raw Authorization header for manual curl / test requests
    raw_auth_header = request.headers.get("Authorization")
    
    token = None
    if credentials and credentials.credentials:
        token = credentials.credentials
    elif raw_auth_header and raw_auth_header.startswith("Bearer "):
        token = raw_auth_header.split("Bearer ", 1)[1].strip()

    if not token or token == "<token>" or token == "<token_here>":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Access token required"}
        )

    try:
        user_response = supabase.auth.get_user(token)
        if not user_response or not getattr(user_response, "user", None):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "Invalid or expired token"}
            )
            
        user = user_response.user
        return {
            "id": getattr(user, "id", None),
            "email": getattr(user, "email", None),
            "created_at": getattr(user, "created_at", None),
            "raw_token": token
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Invalid or expired token"}
        )
