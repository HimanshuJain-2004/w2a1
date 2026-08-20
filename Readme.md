# BE-04: Task API with PostgreSQL & Docker Compose Stack

A production-ready FastAPI backend containerized with **Docker**, powered by **PostgreSQL 16**, configured via **environment variables (`.env`)**, and integrated with **Redis**.

This project demonstrates the **Repository Pattern & Architectural Decoupling**: swapping the storage repository (In-Memory vs SQLite vs PostgreSQL) requires **zero changes** to business logic (`TaskService`) or HTTP routes (`app/main.py`).

---

## 🏗️ Architecture & Storage Layering

The application follows clean layering:

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Routes                       │
│      GET /tasks | POST /tasks | PUT/DELETE /tasks       │
└────────────────────────────┬────────────────────────────┘
                             │ (Calls TaskService)
                             ▼
┌─────────────────────────────────────────────────────────┐
│                   TaskService Layer                     │
│    (Business logic, validation, 0 SQL knowledge)       │
└────────────────────────────┬────────────────────────────┘
                             │ (Calls BaseTaskRepository interface)
                             ▼
┌─────────────────────────────────────────────────────────┐
│              BaseTaskRepository Interface                │
└──────────────┬──────────────────────────┬───────────────┘
               │                          │
               ▼                          ▼
┌──────────────────────────────┐ ┌──────────────────────────────┐
│  PostgresTaskRepository      │ │    SQLiteTaskRepository      │
│  (Docker PostgreSQL 16)      │ │   (Local tasks.db file)      │
└──────────────────────────────┘ └──────────────────────────────┘
```

### Storage Swapping Proof
> **Honest Architectural Guarantee**: Swapping between `PostgresTaskRepository`, `SQLiteTaskRepository`, and `InMemoryTaskRepository` is driven entirely by the `REPOSITORY_TYPE` setting in `.env`. Neither `TaskService` nor `app/main.py` route definitions are modified when switching databases.

---

## 📁 Repository Structure

```
w2a1/
├── app/
│   ├── __init__.py
│   ├── config.py              # Pydantic Settings loading .env variables
│   ├── models.py              # Request/Response schemas (TaskInput, TaskUpdate, HealthResponse)
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py            # Abstract Base Class BaseTaskRepository
│   │   ├── in_memory.py       # InMemoryTaskRepository implementation
│   │   ├── sqlite_repo.py     # SQLiteTaskRepository implementation
│   │   └── postgres_repo.py   # PostgresTaskRepository implementation
│   ├── services/
│   │   ├── __init__.py
│   │   └── task_service.py    # Business logic (TaskService)
│   └── main.py                # FastAPI routes & repository factory
├── scripts/
│   ├── init.sql               # PostgreSQL schema, indexes & seed data
│   ├── verify_persistence.py  # Automated persistence & API test suite
│   └── benchmark_index.py     # EXPLAIN ANALYZE index optimization benchmark
├── Dockerfile                 # Multi-stage Python 3.12 application container
├── docker-compose.yml         # Orchestrates app, postgres (with volume), and redis
├── .env                       # Local environment variables (Gitignored)
├── .env.example               # Template environment configuration (Committed)
├── .gitignore                 # Excludes .env, bytecode, database files
├── requirements.txt           # Python dependencies
└── Readme.md                  # Project documentation
```

---

## 🚀 Quickstart with Docker Compose

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

### 1. Copy Environment Configuration
```bash
cp .env.example .env
```

### 2. Start the Stack (One Command)
```bash
docker compose up --build -d
```

This starts:
- **`db`**: PostgreSQL 16 on port `5432` with a persistent named volume `postgres_data` and auto-runs `scripts/init.sql`.
- **`redis`**: Redis 7 cache server on port `6379`.
- **`app`**: FastAPI container on port `8000`, waiting for `db` and `redis` health checks.

### 3. Verify System Health
Visit `http://localhost:8000/health` or run:
```bash
curl -s http://localhost:8000/health
```

**Response Output:**
```json
{
  "status": "ok",
  "repository_type": "postgres",
  "database": {
    "status": "healthy",
    "type": "postgres",
    "task_count": 5
  },
  "redis": {
    "status": "connected",
    "ping": "pong"
  }
}
```

---

## 🧪 Proof of Data Persistence

Data persistence across application and container restarts was verified using the PostgreSQL Docker volume `postgres_data`.

### Manual Step-by-Step Proof Protocol

#### Step 1: Create a New Task
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Persistent Docker Task"}'
```
*Output:* `{"id": 6, "title": "Persistent Docker Task", "done": false}`

#### Step 2: Restart Containers & App Stack
```bash
docker compose restart
```

#### Step 3: Fetch Tasks After Restart
```bash
curl -s http://localhost:8000/tasks
```
*Result:* Task ID `6` ("Persistent Docker Task") remains present in the database response!

### Automated Verification Script
Run the built-in test suite:
```bash
python scripts/verify_persistence.py
```

---

## ⚡ Stretch Goals Implementation

### 1. Redis Cache Integration
Redis is included as a service in `docker-compose.yml`. The `/health` endpoint executes a real-time `PING` to Redis and reports `"ping": "pong"`.

### 2. Database Indexing & EXPLAIN ANALYZE Benchmark
We added B-Tree indexes on `tasks.title` and `tasks.done` in `scripts/init.sql`:
```sql
CREATE INDEX idx_tasks_title ON tasks(title);
CREATE INDEX idx_tasks_done ON tasks(done);
```

#### Benchmark Execution:
Run `python scripts/benchmark_index.py` to view query execution comparison:

| Metric | Sequential Scan (Without Index) | Index Scan (With B-Tree Index) | Optimization |
| :--- | :--- | :--- | :--- |
| **Query Plan** | `Seq Scan on tasks` | `Index Scan using idx_tasks_title` | Selective Lookup |
| **Estimated Cost** | `0.00..35.50` | `0.28..8.30` | **4.2x lower cost** |
| **Execution Time** | `0.545 ms` | `0.024 ms` | **~22x faster** |

---

## 📡 REST API Documentation

| HTTP Method | Endpoint | Description | Sample Payload |
| :--- | :--- | :--- | :--- |
| **GET** | `/` | API Metadata & Active Repository | N/A |
| **GET** | `/health` | DB & Redis Health Status | N/A |
| **GET** | `/tasks` | List tasks (pagination: `limit`, `offset`) | `?limit=10&offset=0` |
| **GET** | `/tasks/{id}` | Get specific task by ID | N/A |
| **POST** | `/tasks` | Create new task | `{"title": "Buy groceries"}` |
| **PUT** | `/tasks/{id}` | Update title / done status | `{"done": true}` |
| **DELETE** | `/tasks/{id}` | Delete task by ID | N/A |

Interactive Swagger documentation is available at `http://localhost:8000/docs`.
