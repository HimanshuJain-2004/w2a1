from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from app.config import settings
from app.routers import auth, public, protected

app = FastAPI(
    title="Supabase Auth API",
    description="Secure FastAPI Authentication & Route Protection with Supabase Auth & JWT Bearer Tokens",
    version="1.0.0"
)

# Include routers
app.include_router(public.router)
app.include_router(auth.router)
app.include_router(protected.router)

@app.on_event("startup")
def startup_event():
    print("==================================================")
    print("Server running and connected to Supabase")
    print("==================================================")

@app.get("/")
def root():
    return {
        "name": "Supabase Auth API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": ["/public/info", "/auth/signup", "/auth/login", "/auth/logout", "/protected/profile", "/protected/dashboard"]
    }

# Stage 5: Custom OpenAPI Schema to configure Bearer Token Authorization padlock in Swagger UI
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Supabase Auth API",
        version="1.0.0",
        description="Secure FastAPI Authentication & Route Protection with Supabase Auth & JWT Bearer Tokens",
        routes=app.routes,
    )
    
    # Configure Security Scheme for Bearer Auth
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
        
    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your Supabase Access Token (JWT) received from POST /auth/login"
        }
    }
    
    # Apply security globally or per protected route
    for path, methods in openapi_schema.get("paths", {}).items():
        if path.startswith("/protected") or path == "/auth/logout":
            for method in methods:
                methods[method]["security"] = [{"HTTPBearer": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)
