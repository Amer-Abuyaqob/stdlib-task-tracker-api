import threading
import time
import json
from http.server import HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.server import TaskHandler
from app.db import init_db


def start_server_in_thread(port: int):
    init_db()
    httpd = HTTPServer(("127.0.0.1", port), TaskHandler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    # Small delay to ensure server is ready
    time.sleep(0.2)
    return httpd


def test_health():
    port = 8001
    httpd = start_server_in_thread(port)
    with urlopen(f"http://127.0.0.1:{port}/health") as resp:
        assert resp.status == 200
        data = json.loads(resp.read().decode("utf-8"))
        assert data.get("status") == "ok"
    httpd.shutdown()


def test_crud_flow():
    port = 8002
    httpd = start_server_in_thread(port)

    # Create
    create_body = json.dumps({"title": "Test task", "priority": 2}).encode("utf-8")
    req = Request(
        f"http://127.0.0.1:{port}/tasks",
        data=create_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(req) as resp:
        assert resp.status == 201
        created = json.loads(resp.read().decode("utf-8"))
        task_id = created["id"]

    # Get by id
    with urlopen(f"http://127.0.0.1:{port}/tasks/{task_id}") as resp:
        assert resp.status == 200
        got = json.loads(resp.read().decode("utf-8"))
        assert got["title"] == "Test task"

    httpd.shutdown()


