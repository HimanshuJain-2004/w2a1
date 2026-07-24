# My First CRUD API

This is a small backend API built with Python, FastAPI, and SQLite that manages a to-do list with persistent storage.

## Why SQLite
SQLite was chosen because it is lightweight, built into Python, and requires no separate database server. It makes the app easy to run locally with a single file database.

## Where the database file is stored
The app stores data in a local `tasks.db` file generated in the project root directory.

## How to Install & Run
1. Install dependencies: `pip install fastapi uvicorn`
2. Run the server: `uvicorn main:app --reload`
3. Access the API at `http://localhost:8000` or view the interactive docs at `http://localhost:8000/docs`

## Endpoints

| CRUD Operation | HTTP Method | Endpoint | Meaning |
| :--- | :--- | :--- | :--- |
| Create | POST | `/tasks` | Add a new task |
| Read | GET | `/tasks` | List tasks with optional pagination |
| Read | GET | `/tasks/{id}` | Get a specific task by ID |
| Update | PUT | `/tasks/{id}` | Update an existing task |
| Delete | DELETE | `/tasks/{id}` | Remove a task |

## Optional Extras

### Pagination
I added pagination to the `GET /tasks` endpoint. Real APIs never return "everything" because doing so with a massive database would consume too much memory and slow down the response time, potentially crashing the server or the client. By accepting `limit` and `offset` query parameters, the client can request smaller, manageable chunks of data.

Example: `GET /tasks?limit=2&offset=2`

## Example SQL Query
Open `tasks.db` in DB Browser for SQLite and run queries such as:

```sql
SELECT * FROM tasks;
SELECT COUNT(*) FROM tasks;
```

## Example curl Output
curl -i http://localhost:8000/tasks
HTTP/1.1 200 OK
date: Fri, 24 Jul 2026 18:52:12 GMT
server: uvicorn
content-length: 112
content-type: application/json

[{"id":1,"title":"Buy milk","done":false},{"id":2,"title":"Do W3 assignment","done":false},{"id":3,"title":"Learn SQL","done":false}]

## DB Browser Screenshot
![DB Browser Screenshot](image-1.png)


