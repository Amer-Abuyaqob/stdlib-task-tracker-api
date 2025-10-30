# Stdlib Task Tracker API

Minimal REST-style backend using only the Python standard library.

- http.server for HTTP
- sqlite3 for storage
- json for request/response bodies

No third-party packages. Simple to run and easy to explain.

## Table of Contents

- [Quick Start](#quick-start)
- [Windows (PowerShell) Examples](#windows-powershell-examples)
- [Endpoints](#endpoints)
- [Tests](#tests)
- [Structure](#structure)
- [Design Choices](#design-choices)
- [Troubleshooting](#troubleshooting)
- [More Docs](#more-docs)
- [License](#license)

## Quick Start

Prerequisites: Python 3.10+

Run from this folder:

```bash
python -m app.server
```

Server: `http://127.0.0.1:8000`

Health check:

```
http://127.0.0.1:8000/health
```

Expected: `{ "status": "ok" }`

## Windows (PowerShell) Examples

Set base URL:

```powershell
$base = "http://127.0.0.1:8000"
```

Create a task:

```powershell
Invoke-RestMethod -Method Post -Uri "$base/tasks" -ContentType "application/json" -Body (@{ title="Learn APIs"; priority=2 } | ConvertTo-Json)
```

List tasks:

```powershell
Invoke-RestMethod -Uri "$base/tasks"
```

Get by id:

```powershell
Invoke-RestMethod -Uri "$base/tasks/1"
```

Update a task:

```powershell
Invoke-RestMethod -Method Patch -Uri "$base/tasks/1" -ContentType "application/json" -Body (@{ status="in_progress"; priority=3 } | ConvertTo-Json)
```

Delete a task:

```powershell
Invoke-WebRequest -Method Delete -Uri "$base/tasks/1"
```

Stats:

```powershell
Invoke-RestMethod -Uri "$base/tasks/stats"
```

## Endpoints

- GET `/health` — server status
- POST `/tasks` — create task
- GET `/tasks` — list (filters, sorting, pagination)
- GET `/tasks/{id}` — fetch one
- PATCH `/tasks/{id}` — partial update
- DELETE `/tasks/{id}` — delete
- GET `/tasks/stats` — counts and overdue

List query params:

- `status` (todo|in_progress|done)
- `priority` (1..5)
- `q` (search title/description)
- `due_before`, `due_after` (YYYY-MM-DD)
- `sort` (created_at|priority|due_date), `order` (asc|desc)
- `page`, `page_size` (default 1, 10; max 100)

## Tests

```bash
python -m pytest -q
```

(Or run `tests/test_server.py` with your preferred runner.)

## Structure

```
stdlib-task-tracker-api/
  app/
    db.py
    repository.py
    server.py
    validation.py
  tests/
    test_server.py
  TASKS_API_README.md
  README.md
```

## Design Choices

- Standard library only → zero setup, easy to explain in interviews
- `BaseHTTPRequestHandler` → simple routing by paths/methods
- Parameterized SQL → prevents injection
- Validation functions → clear input rules
- JSON responses with proper HTTP codes

## Troubleshooting

- Import error `No module named 'app'` → run from this folder with: `python -m app.server`
- `{ "error": "Not found" }` → use valid routes like `/health`, `/tasks`, `/tasks/1`

## More Docs

- API reference: `API_REFERENCE.md`
- Architecture: `ARCHITECTURE.md`
- Interview notes: `INTERVIEW_NOTES.md`

## License

MIT
