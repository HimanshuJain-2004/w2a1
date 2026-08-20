"""
Automated Verification Suite for Supabase Auth FastAPI Application (BE-03)
"""

import os
import sys

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app

def run_auth_verification():
    client = TestClient(app)
    
    print("==================================================")
    print("STAGE 0 — Server Setup & Supabase Connection")
    print("==================================================")
    res_root = client.get("/")
    assert res_root.status_code == 200
    print("  [SUCCESS] Server running and responding at root endpoint!\n")
    
    print("==================================================")
    print("STAGE 1 — Open Auth: Sign Up & Log In")
    print("==================================================")
    test_email = "intern_test@example.com"
    test_password = "SecurePassword123!"
    
    # 1. Validation check for missing fields
    res_invalid_signup = client.post("/auth/signup", json={"email": "", "password": ""})
    assert res_invalid_signup.status_code == 400
    assert "error" in res_invalid_signup.json()
    print("  [SUCCESS] POST /auth/signup empty body validation returned 400 Bad Request")
    
    # 2. Sign Up
    res_signup = client.post("/auth/signup", json={"email": test_email, "password": test_password})
    assert res_signup.status_code == 201
    assert "user" in res_signup.json()
    print("  [SUCCESS] POST /auth/signup returned 201 Created with user object")
    
    # 3. Invalid Login
    res_bad_login = client.post("/auth/login", json={"email": test_email, "password": "WrongPassword"})
    assert res_bad_login.status_code == 401
    assert res_bad_login.json()["error"] == "Invalid login credentials"
    print("  [SUCCESS] POST /auth/login bad credentials returned 401 Unauthorized")
    
    # 4. Valid Login
    res_login = client.post("/auth/login", json={"email": test_email, "password": test_password})
    assert res_login.status_code == 200
    login_data = res_login.json()
    assert "access_token" in login_data
    assert "refresh_token" in login_data
    access_token = login_data["access_token"]
    print(f"  [SUCCESS] POST /auth/login returned 200 OK with access_token: {access_token[:25]}...\n")
    
    print("==================================================")
    print("STAGE 2 & 3 — Public Route & Protected Token Verification")
    print("==================================================")
    # Public route
    res_public = client.get("/public/info")
    assert res_public.status_code == 200
    assert "Welcome stranger!" in res_public.json()["message"]
    print("  [SUCCESS] GET /public/info returned 200 OK")
    
    # Unverified protected route (No token)
    res_unverified = client.get("/protected/profile")
    assert res_unverified.status_code == 401
    print("  [SUCCESS] GET /protected/profile without token returned 401 Unauthorized")
    
    # Tampered / Invalid token
    res_tampered = client.get("/protected/profile", headers={"Authorization": "Bearer InvalidTokenValue"})
    assert res_tampered.status_code == 401
    print("  [SUCCESS] GET /protected/profile with tampered token returned 401 Unauthorized")
    
    # Valid Token Verification
    res_profile = client.get("/protected/profile", headers={"Authorization": f"Bearer {access_token}"})
    assert res_profile.status_code == 200
    profile_data = res_profile.json()
    assert profile_data["email"] == test_email
    print(f"  [SUCCESS] GET /protected/profile with valid Bearer token returned 200 OK (User ID: {profile_data['id']})\n")
    
    print("==================================================")
    print("STAGE 4 — Middleware Protection & Logout")
    print("==================================================")
    # Second protected route using dependency
    res_dashboard = client.get("/protected/dashboard", headers={"Authorization": f"Bearer {access_token}"})
    assert res_dashboard.status_code == 200
    print("  [SUCCESS] GET /protected/dashboard returned 200 OK via reusable dependency")
    
    # Logout
    res_logout = client.post("/auth/logout", headers={"Authorization": f"Bearer {access_token}"})
    assert res_logout.status_code == 204
    print("  [SUCCESS] POST /auth/logout returned 204 No Content\n")
    
    print("==================================================")
    print("STAGE 5 — Swagger UI & OpenAPI Configuration")
    print("==================================================")
    res_openapi = client.get("/openapi.json")
    assert res_openapi.status_code == 200
    schema = res_openapi.json()
    assert "HTTPBearer" in schema["components"]["securitySchemes"]
    print("  [SUCCESS] OpenAPI schema configured with HTTPBearer security scheme for Swagger UI!\n")
    
    print("==================================================")
    print("ALL STAGE VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_auth_verification()
