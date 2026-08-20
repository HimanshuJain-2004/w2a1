# BE-03: Auth - Login & Protect (FastAPI + Supabase Auth)

A secure Python FastAPI application demonstrating modern web security using **Supabase** as an **Identity Provider (IdP)**, **JSON Web Tokens (JWTs)**, **FastAPI HTTPBearer Dependencies**, and interactive **Swagger UI (`/docs`)**.

---

## 🔒 The Trust Triangle Architecture

Authentication in this API relies on a 3-way trust triangle:

```
                  ┌───────────────────────────────┐
                  │    Identity Provider (IdP)    │
                  │        Supabase Auth          │
                  └───────▲───────────────┬───────┘
                          │               │
     1. Credentials       │               │ 2. JWT Access Token
     (email & password)   │               │
                          │               ▼
┌─────────────────────────┴───────────────────────────────┐
│                      Client / User                      │
└─────────────────────────┬───────────────────────────────┘
                          │
     3. Request + Header  │ (Authorization: Bearer <token>)
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Backend                      │
│   (Verifies JWT via supabase.auth.get_user(token))      │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Quickstart & Local Setup

### 1. Prerequisites
- Python 3.10+ installed.

### 2. Environment Configuration
Copy the template environment file to `.env`:
```bash
cp .env.example .env
```

Configure your credentials in `.env`:
```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your_supabase_anon_key
PORT=8000
```
> **Security Notice**: `.env` is listed in `.gitignore` and must **never** be committed to GitHub.

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Server
Execute the server using Uvicorn or Python module runner:
```bash
python -m app.main
```
or
```bash
uvicorn app.main:app --port 8000 --reload
```
*Console Checkpoint:* The server will output `Server running and connected to Supabase`.

---

## 📡 API Endpoints Reference

| HTTP Method | Endpoint | Auth Required | Status Codes | Description |
| :--- | :--- | :--- | :--- | :--- |
| **POST** | `/auth/signup` | Public | `201 Created`, `400 Bad Request` | Register a new user with email & password |
| **POST** | `/auth/login` | Public | `200 OK`, `400 Bad Request`, `401 Unauthorized` | Authenticate credentials & return JWT Access Token |
| **POST** | `/auth/logout` | Protected (`Bearer`) | `204 No Content`, `401 Unauthorized` | Terminate user session with Supabase Auth |
| **GET** | `/public/info` | Public | `200 OK` | Publicly accessible information endpoint |
| **GET** | `/protected/profile` | Protected (`Bearer`) | `200 OK`, `401 Unauthorized` | Retrieve private authenticated user metadata |
| **GET** | `/protected/dashboard` | Protected (`Bearer`) | `200 OK`, `401 Unauthorized` | Second protected endpoint via reusable middleware |

---

## 🔑 Testing via Swagger UI (`/docs`)

FastAPI automatically serves interactive Swagger documentation at `http://localhost:8000/docs`.

1. Open `http://localhost:8000/docs` in your browser.
2. Execute `POST /auth/login` with your registered credentials.
3. Copy the `access_token` string from the JSON response.
4. Click the **Authorize 🔓** padlock button at the top right of the Swagger UI.
5. Paste your token into the **Value** box and click **Authorize**.
6. All protected endpoints (`/protected/profile`, `/protected/dashboard`, `/auth/logout`) will display a locked padlock 🔒 and include `Authorization: Bearer <token>` automatically!

---

## 🤖 ★ Stage 7 — Bonus: The AI Rematch Analysis

### 1. Token Extraction & Header Parsing
- **Implementation**: The token parsing logic checks both FastAPI `HTTPBearer` credentials and raw `Authorization` headers. It explicitly handles cases where the `Bearer ` prefix has trailing spaces or non-standard casing.
- **AI Behavior**: AI prompts often generate basic `.split(" ")[1]` logic which crashes with `IndexError` when given malformed headers or missing spaces. Our implementation safely validates header formatting before slicing.

### 2. Security Flaws & Status Code Compliance
- **Missing vs Invalid Tokens**: The assignment requires distinct error messages:
  - Missing token -> `401 Unauthorized` with `{"error": "Access token required"}`
  - Invalid/expired token -> `401 Unauthorized` with `{"error": "Invalid or expired token"}`
- **AI Behavior**: Standard AI templates tend to throw generic `403 Forbidden` or `500 Internal Server Error` exceptions. Our custom dependency ensures compliance with `401 Unauthorized` status codes.

### 3. Prompt vs Assumptions Summary
- Prompting AI required explicit instructions to prevent it from storing passwords in plain text or introducing custom JWT secret signing keys rather than utilizing `supabase.auth.get_user(token)`.
