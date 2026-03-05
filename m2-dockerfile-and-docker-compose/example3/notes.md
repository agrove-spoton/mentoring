# Example 3 — Python + PostgreSQL with Docker Compose

A simple task-list API (Flask) backed by a PostgreSQL database, wired together with Docker Compose.

## How to run

```bash
docker compose up --build
```

## Swagger UI

Open [http://localhost:5000/](http://localhost:5000/) in a browser to access the interactive Swagger docs where you can test all endpoints directly.

## Try the API (curl)

```bash
# Create a task
curl -X POST http://localhost:5000/tasks/ -H "Content-Type: application/json" -d '{"title":"Learn Docker Compose"}'

# List tasks
curl http://localhost:5000/tasks/

# Toggle a task's done status
curl -X PATCH http://localhost:5000/tasks/1
```

## Key concepts demonstrated

- **Multi-service composition** — `app` (Python) and `db` (Postgres) run as separate containers
- **`depends_on`** — ensures the database container starts before the app
- **Environment variables** — the app reads DB connection details from env vars set in the compose file
- **Named volumes** (`pgdata`) — database data persists across `docker compose down` / `up` cycles
- **Service networking** — the app connects to the database using the service name `db` as the hostname
