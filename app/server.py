import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
from urllib.parse import parse_qs
from typing import Tuple

from app.db import init_db, get_connection
from app.repository import create_task, get_task_by_id, list_tasks, update_task_partial, delete_task, get_stats
from app.validation import validate_task_create, validate_task_update


def json_response(handler: BaseHTTPRequestHandler, status: int, data: dict) -> None:
    body = json.dumps(data).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def error(handler: BaseHTTPRequestHandler, status: int, message: str) -> None:
    json_response(handler, status, {"error": message})


def read_json(handler: BaseHTTPRequestHandler) -> Tuple[dict, str]:
    try:
        length = int(handler.headers.get("Content-Length", "0"))
    except ValueError:
        return {}, "Invalid Content-Length"
    try:
        raw = handler.rfile.read(length) if length > 0 else b""
        return (json.loads(raw.decode("utf-8")) if raw else {}), ""
    except json.JSONDecodeError:
        return {}, "Invalid JSON body"


class TaskHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):  # Minimal CORS support for local testing
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            return json_response(self, 200, {"status": "ok"})

        if parsed.path == "/tasks":
            qs = parse_qs(parsed.query)
            status = (qs.get("status", [None])[0]) or None
            priority_raw = (qs.get("priority", [None])[0])
            try:
                priority = int(priority_raw) if priority_raw is not None else None
            except ValueError:
                return error(self, 400, "priority must be integer")
            q = (qs.get("q", [None])[0]) or None
            due_before = (qs.get("due_before", [None])[0]) or None
            due_after = (qs.get("due_after", [None])[0]) or None

            sort = (qs.get("sort", ["created_at"])[0])
            order = (qs.get("order", ["desc"])[0])
            page_raw = qs.get("page", ["1"])[0]
            page_size_raw = qs.get("page_size", ["10"])[0]
            try:
                page = max(1, int(page_raw))
                page_size = min(100, max(1, int(page_size_raw)))
            except ValueError:
                return error(self, 400, "page and page_size must be integers")
            offset = (page - 1) * page_size

            filters = {
                "status": status,
                "priority": priority,
                "q": q,
                "due_before": due_before,
                "due_after": due_after,
            }
            with get_connection() as conn:
                items, total = list_tasks(conn, filters, sort, order, offset, page_size)
            return json_response(
                self,
                200,
                {
                    "items": items,
                    "page": page,
                    "page_size": page_size,
                    "total": total,
                },
            )

        if parsed.path == "/tasks/stats":
            with get_connection() as conn:
                stats = get_stats(conn)
            return json_response(self, 200, stats)

        if parsed.path.startswith("/tasks/"):
            try:
                task_id = int(parsed.path.split("/")[-1])
            except ValueError:
                return error(self, 400, "Invalid task id")
            with get_connection() as conn:
                task = get_task_by_id(conn, task_id)
            if not task:
                return error(self, 404, "Task not found")
            return json_response(self, 200, task)

        return error(self, 404, "Not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/tasks":
            body, err = read_json(self)
            if err:
                return error(self, 400, err)
            valid, msg = validate_task_create(body)
            if not valid:
                return error(self, 400, msg)
            try:
                with get_connection() as conn:
                    task = create_task(conn, body)
                return json_response(self, 201, task)
            except sqlite3.IntegrityError as e:
                return error(self, 400, f"DB constraint error: {e}")
        return error(self, 404, "Not found")

    def do_PATCH(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/tasks/"):
            try:
                task_id = int(parsed.path.split("/")[-1])
            except ValueError:
                return error(self, 400, "Invalid task id")
            body, err = read_json(self)
            if err:
                return error(self, 400, err)
            valid, msg = validate_task_update(body)
            if not valid:
                return error(self, 400, msg)
            try:
                with get_connection() as conn:
                    updated = update_task_partial(conn, task_id, body)
                if not updated:
                    return error(self, 404, "Task not found")
                return json_response(self, 200, updated)
            except sqlite3.IntegrityError as e:
                return error(self, 400, f"DB constraint error: {e}")
        return error(self, 404, "Not found")

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/tasks/"):
            try:
                task_id = int(parsed.path.split("/")[-1])
            except ValueError:
                return error(self, 400, "Invalid task id")
            with get_connection() as conn:
                ok = delete_task(conn, task_id)
            if not ok:
                return error(self, 404, "Task not found")
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        return error(self, 404, "Not found")


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    init_db()
    httpd = HTTPServer((host, port), TaskHandler)
    print(f"Server running on http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()


