# Architecture

This project is intentionally simple and uses only Python standard library.

## Modules

- `app/server.py` — HTTP layer
  - Parses paths like `/tasks` or `/tasks/1`
  - Reads JSON request bodies and returns JSON responses
  - Maps HTTP methods to handlers (GET/POST/PATCH/DELETE)
- `app/repository.py` — Database access
  - Parameterized SQL for CRUD, list with filters, and stats
  - Converts `sqlite3.Row` to plain dicts
- `app/db.py` — Database setup
  - Creates `tasks` table if not exists
  - Provides `get_connection()` and ISO timestamp helper
- `app/validation.py` — Input rules
  - Validates task creation and updates

## Request Flow

1. HTTP request arrives (e.g. `POST /tasks`)
2. `server.py` reads and validates JSON
3. Calls `repository.py` to run SQL (insert/select/update/delete)
4. Returns JSON with proper status code

## Data Model

Table `tasks`:

- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `title` TEXT NOT NULL (1–120)
- `description` TEXT NULL
- `status` TEXT NOT NULL in (todo, in_progress, done)
- `priority` INTEGER NOT NULL 1..5
- `due_date` TEXT NULL (YYYY-MM-DD)
- `created_at` TEXT NOT NULL (ISO)
- `updated_at` TEXT NOT NULL (ISO)

## Design Goals

- Minimal dependencies (stdlib-only)
- Safe SQL (parameterized)
- Small functions, easy-to-read code
- Clear errors as JSON `{ "error": "message" }`
