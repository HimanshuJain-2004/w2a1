import os
import uuid
import datetime
from supabase import create_client, Client
from app.config import settings

class LocalMockAuth:
    """
    Local mock fallback for Supabase Auth when running without live Supabase credentials.
    Supports signup, login with password, get_user token verification, and sign_out.
    """
    def __init__(self):
        self._users = {}  # email -> user dict
        self._tokens = {}  # access_token -> user dict

    def sign_up(self, credentials: dict):
        email = credentials.get("email")
        password = credentials.get("password")
        if email in self._users:
            class MockErrorResponse:
                user = None
                session = None
            return MockErrorResponse()
        
        user_id = str(uuid.uuid4())
        user_data = {
            "id": user_id,
            "email": email,
            "created_at": datetime.datetime.utcnow().isoformat() + "Z",
            "password": password
        }
        self._users[email] = user_data
        
        class MockUserObj:
            def __init__(self, d):
                self.id = d["id"]
                self.email = d["email"]
                self.created_at = d["created_at"]
        
        class MockSignUpResponse:
            user = MockUserObj(user_data)
            session = None
            
        return MockSignUpResponse()

    def sign_in_with_password(self, credentials: dict):
        email = credentials.get("email")
        password = credentials.get("password")
        user_data = self._users.get(email)
        
        if not user_data or user_data["password"] != password:
            raise Exception("Invalid login credentials")
            
        access_token = f"demo_jwt_access_token_{user_data['id']}_{uuid.uuid4().hex[:8]}"
        refresh_token = f"demo_jwt_refresh_token_{uuid.uuid4().hex[:8]}"
        self._tokens[access_token] = user_data
        
        class MockUserObj:
            def __init__(self, d):
                self.id = d["id"]
                self.email = d["email"]
                self.created_at = d["created_at"]

        class MockSession:
            def __init__(self, acc, ref):
                self.access_token = acc
                self.refresh_token = ref

        class MockAuthResponse:
            user = MockUserObj(user_data)
            session = MockSession(access_token, refresh_token)
            
        return MockAuthResponse()

    def get_user(self, jwt: str):
        if not jwt or jwt not in self._tokens:
            class MockInvalidResponse:
                user = None
            return MockInvalidResponse()
            
        user_data = self._tokens[jwt]
        class MockUserObj:
            def __init__(self, d):
                self.id = d["id"]
                self.email = d["email"]
                self.created_at = d["created_at"]
        
        class MockUserResponse:
            user = MockUserObj(user_data)
        return MockUserResponse()

    def sign_out(self, scope="global"):
        # Sign out mock cleanup
        pass

class MockSupabaseClient:
    def __init__(self):
        self.auth = LocalMockAuth()

def get_supabase_client() -> Client:
    """
    Initialize Supabase Client with real SDK or local fallback client if URL is default/demo.
    """
    url = settings.SUPABASE_URL
    key = settings.SUPABASE_KEY
    
    if not url or "your-supabase-project" in url or "demo-auth-project" in url or not key:
        return MockSupabaseClient()
        
    try:
        return create_client(url, key)
    except Exception as err:
        print(f"[Supabase Client Warning] Connecting to Supabase failed: {err}. Using local auth client.")
        return MockSupabaseClient()

supabase: Client = get_supabase_client()
