from fastapi import APIRouter, Response, Depends, status
from fastapi.responses import JSONResponse
from typing import Dict, Any

from app.schemas import AuthInput
from app.supabase_client import supabase
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: AuthInput):
    email = payload.email.strip() if payload.email else ""
    password = payload.password.strip() if payload.password else ""

    if not email or not password:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Email and password are required"}
        )

    try:
        res = supabase.auth.sign_up({"email": email, "password": password})
        user = getattr(res, "user", None)
        
        if not user:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": "User registration failed"}
            )
            
        user_info = {
            "id": getattr(user, "id", None),
            "email": getattr(user, "email", email),
            "created_at": getattr(user, "created_at", None)
        }
        return JSONResponse(status_code=status.HTTP_201_CREATED, content={"user": user_info})
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": str(e)}
        )

@router.post("/login")
def login(payload: AuthInput):
    email = payload.email.strip() if payload.email else ""
    password = payload.password.strip() if payload.password else ""

    if not email or not password:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Email and password are required"}
        )

    try:
        res = supabase.auth.sign_in_with_password({"email": email, "password": password})
        session = getattr(res, "session", None)
        user = getattr(res, "user", None)

        if not session or not getattr(session, "access_token", None):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": "Invalid login credentials"}
            )

        return {
            "access_token": session.access_token,
            "refresh_token": getattr(session, "refresh_token", ""),
            "user": {
                "id": getattr(user, "id", None),
                "email": getattr(user, "email", email),
                "created_at": getattr(user, "created_at", None)
            }
        }
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": "Invalid login credentials"}
        )

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(current_user: Dict[str, Any] = Depends(get_current_user)):
    token = current_user.get("raw_token")
    try:
        if token:
            supabase.auth.sign_out(token)
    except Exception:
        pass
    return Response(status_code=status.HTTP_204_NO_CONTENT)
