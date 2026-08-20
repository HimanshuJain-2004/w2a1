from fastapi import APIRouter, Depends
from typing import Dict, Any

from app.dependencies import get_current_user
from app.schemas import ProfileResponse

router = APIRouter(prefix="/protected", tags=["Protected"])

@router.get("/profile", response_model=ProfileResponse)
def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "created_at": current_user["created_at"],
        "role": "authenticated_user"
    }

@router.get("/dashboard")
def get_dashboard(current_user: Dict[str, Any] = Depends(get_current_user)):
    return {
        "message": f"Welcome to your protected dashboard, {current_user['email']}!",
        "user_id": current_user["id"],
        "status": "authenticated_session_active"
    }
