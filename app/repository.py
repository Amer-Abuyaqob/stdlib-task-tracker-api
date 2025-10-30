from typing import Optional, Dict, Any, List, Tuple
import sqlite3

from app.db import now_iso
from datetime import datetime


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "priority": row["priority"],
        "due_date": row["due_date"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_task(conn: sqlite3.Connection, data: Dict[str, Any]) -> Dict[str, Any]:
    now = now_iso()
    cur = conn.execute(
        """
        INSERT INTO tasks (title, description, status, priority, due_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["title"],
            data.get("description"),
            data.get("status", "todo"),
            int(data.get("priority", 3)),
            data.get("due_date"),
            now,
            now,
        ),
    )
    task_id = cur.lastrowid
    conn.commit()
    return get_task_by_id(conn, task_id)  # type: ignore[return-value]


def get_task_by_id(conn: sqlite3.Connection, task_id: int) -> Optional[Dict[str, Any]]:
    cur = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    return row_to_dict(row) if row else None


def list_tasks(
    conn: sqlite3.Connection,
    filters: Dict[str, Any],
    sort: str,
    order: str,
    offset: int,
    limit: int,
) -> Tuple[List[Dict[str, Any]], int]:
    where = []
    params: List[Any] = []

    if "status" in filters and filters["status"]:
        where.append("status = ?")
        params.append(filters["status"])
    if "priority" in filters and filters["priority"] is not None:
        where.append("priority = ?")
        params.append(int(filters["priority"]))
    if "q" in filters and filters["q"]:
        where.append("(title LIKE ? OR description LIKE ?)")
        q = f"%{filters['q']}%"
        params.extend([q, q])
    if "due_before" in filters and filters["due_before"]:
        where.append("due_date IS NOT NULL AND due_date < ?")
        params.append(filters["due_before"])
    if "due_after" in filters and filters["due_after"]:
        where.append("due_date IS NOT NULL AND due_date > ?")
        params.append(filters["due_after"])

    where_sql = (" WHERE " + " AND ".join(where)) if where else ""

    sort_col = {
        "created_at": "created_at",
        "priority": "priority",
        "due_date": "due_date",
    }.get(sort, "created_at")
    order_sql = "ASC" if order.lower() == "asc" else "DESC"

    # total count
    cur = conn.execute(f"SELECT COUNT(*) as c FROM tasks{where_sql}", params)
    total = int(cur.fetchone()[0])

    # items
    cur = conn.execute(
        f"SELECT * FROM tasks{where_sql} ORDER BY {sort_col} {order_sql} LIMIT ? OFFSET ?",
        (*params, int(limit), int(offset)),
    )
    rows = cur.fetchall()
    return [row_to_dict(r) for r in rows], total


def update_task_partial(
    conn: sqlite3.Connection, task_id: int, updates: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    if not updates:
        return get_task_by_id(conn, task_id)
    fields = []
    params: List[Any] = []
    for key in ("title", "description", "status", "priority", "due_date"):
        if key in updates:
            fields.append(f"{key} = ?")
            params.append(updates[key])
    if not fields:
        return get_task_by_id(conn, task_id)
    fields.append("updated_at = ?")
    params.append(now_iso())
    params.append(task_id)
    cur = conn.execute(
        f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?",
        params,
    )
    if cur.rowcount == 0:
        return None
    conn.commit()
    return get_task_by_id(conn, task_id)


def delete_task(conn: sqlite3.Connection, task_id: int) -> bool:
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cur.rowcount > 0


def get_stats(conn: sqlite3.Connection) -> Dict[str, Any]:
    # counts per status
    cur = conn.execute(
        "SELECT status, COUNT(*) as c FROM tasks GROUP BY status"
    )
    per_status = {row[0]: int(row[1]) for row in cur.fetchall()}

    today = datetime.utcnow().date().isoformat()
    cur = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE due_date IS NOT NULL AND due_date < ? AND status != 'done'",
        (today,),
    )
    overdue = int(cur.fetchone()[0])
    total = sum(per_status.values()) if per_status else 0
    return {
        "total": total,
        "per_status": {
            "todo": per_status.get("todo", 0),
            "in_progress": per_status.get("in_progress", 0),
            "done": per_status.get("done", 0),
        },
        "overdue": overdue,
    }


