# API Reference

Base URL: `http://127.0.0.1:8000`

Content-Type for requests with body: `application/json`

## Health

GET `/health`

- 200: `{ "status": "ok" }`

## Create Task

POST `/tasks`
Body:

```json
{
  "title": "Write resume",
  "description": "Optional text",
  "status": "todo|in_progress|done",
  "priority": 1,
  "due_date": "YYYY-MM-DD"
}
```

Responses:

- 201: created task object
- 400: `{ "error": "message" }`

## Get Task by ID

GET `/tasks/{id}`

- 200: task object
- 404: `{ "error": "Task not found" }`

## List Tasks

GET `/tasks`
Query params (all optional):

- `status` (todo|in_progress|done)
- `priority` (1..5)
- `q` (search in title/description)
- `due_before`, `due_after` (YYYY-MM-DD)
- `sort` (created_at|priority|due_date)
- `order` (asc|desc)
- `page` (>=1, default 1)
- `page_size` (1..100, default 10)

Response 200:

```json
{
  "items": [
    {
      /* task */
    }
  ],
  "page": 1,
  "page_size": 10,
  "total": 0
}
```

## Update Task (Partial)

PATCH `/tasks/{id}`
Body (any subset):

```json
{
  "title": "...",
  "description": "...",
  "status": "todo|in_progress|done",
  "priority": 3,
  "due_date": "YYYY-MM-DD"
}
```

Responses:

- 200: updated task
- 400: validation error
- 404: not found

## Delete Task

DELETE `/tasks/{id}`

- 204: no content
- 404: not found

## Stats

GET `/tasks/stats`

- 200:

```json
{
  "total": 5,
  "per_status": { "todo": 2, "in_progress": 2, "done": 1 },
  "overdue": 1
}
```
